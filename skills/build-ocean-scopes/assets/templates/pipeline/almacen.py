"""Archivos listos para la web, su índice y el manifiesto.

almacen/data/<AAAAMMDD>/<capa>.<huella>.bin   lo que se publica; <capa> en minúsculas y números, sin guiones
dia es la clave de tiempo, siempre UTC: AAAA-MM-DD en un dato diario; en un pronóstico, AAAA-MM-DDTHH (corrida entera) o AAAA-MM-DDTHH+PPP
(corrida y paso en horas).
almacen/indice.json                           {"capas": {capa: {dia: FileRef}}, "avisos": {clave: Notice}}
Varios procesos pueden agregar a la vez: el índice se modifica con candado y se reemplaza de forma atómica."""
import contextlib, datetime as D, fcntl, hashlib, json, os, re
import codec

RAIZ = os.path.abspath(os.environ.get('ALMACEN') or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'almacen'))
DATA, INDICE = os.path.join(RAIZ, 'data'), os.path.join(RAIZ, 'indice.json')
REGION, VENTANA = {{REGION}}, 15              # oeste, sur, este, norte; días navegables
PRINCIPAL = 'cur'                              # los días navegables siguen a esta capa
ATRASO = 12                                    # días previos que se conservan para las capas que llegan tarde
CORRIDAS = 2                                   # en un pronóstico, corridas publicadas
fecha = lambda dia: D.date.fromisoformat(dia[:10])
versiones = lambda r: [x for x in (r, r.get('hd')) if x]      # la normal y, si hay, la de más detalle


def leer():
    """El índice; si un corte de luz lo dañó, su copia; si no, lo último publicado."""
    for f in (INDICE, INDICE + '.copia'):
        try:
            with open(f, encoding='utf-8') as h:
                i = json.load(h)
            if isinstance(i['capas'], dict) and isinstance(i['avisos'], dict):
                return i
        except (OSError, ValueError, KeyError, TypeError):
            pass
    try:
        with open(os.path.join(DATA, 'manifest.json'), encoding='utf-8') as h:
            return dict(capas=json.load(h)['layers'], avisos={})
    except (OSError, ValueError, KeyError):
        return dict(capas={}, avisos={})


@contextlib.contextmanager
def indice():
    """with indice() as i: ... modifica y guarda"""
    os.makedirs(DATA, exist_ok=True)
    with open(os.path.join(RAIZ, '.candado'), 'w') as c:
        fcntl.flock(c, fcntl.LOCK_EX)
        i = leer()
        yield i
        b = json.dumps(i, ensure_ascii=False, indent=1, sort_keys=True).encode()
        codec.write(INDICE, b)
        codec.write(INDICE + '.copia', b)          # de a uno: un corte daña a lo sumo el que se escribe


def horas(dia):
    """Horas desde el inicio del día o de la corrida"""
    t = D.datetime.strptime(dia[:13] if 'T' in dia else dia + 'T00', '%Y-%m-%dT%H').replace(tzinfo=D.timezone.utc)
    return (D.datetime.now(D.timezone.utc) - t).total_seconds() / 3600


def agregar(capa, dia, lon, lat, bandas, hd=None):
    """Codifica y registra un campo. bandas: [(nombre, z[lat, lon], transformación, límites)]
    hd: (lon, lat, bandas) de una versión con más detalle, que la web baja solo a pedido"""
    if not re.fullmatch(r'[a-z][a-z0-9]*', capa):
        raise ValueError('nombre de capa %r: solo minúsculas y números' % capa)
    carpeta, nombre = dia[:10].replace('-', ''), capa + re.sub(r'\D+', '-', dia[10:])
    f, b = codec.store(DATA, carpeta, nombre, codec.encode(capa, dia, lon, lat, bandas))
    ref = dict(f=f, b=b)
    if hd:
        f, b = codec.store(DATA, carpeta, nombre + '-hd', codec.encode(capa, dia, *hd))
        ref['hd'] = dict(f=f, b=b)
    with indice() as i:
        i['capas'].setdefault(capa, {})[dia] = ref


def tiene(capa, dia):
    r = leer()['capas'].get(capa, {}).get(dia)
    return bool(r) and os.path.exists(os.path.join(DATA, r['f']))


def avisar(clave, code=None, capas=(), nivel='warn', fuente=None, ultimo=None):
    """Enciende el aviso `clave`; con code=None lo apaga."""
    with indice() as i:
        i['avisos'].pop(clave, None)
        if code:
            extra = dict(source=fuente, last=ultimo)
            i['avisos'][clave] = dict(id=clave, level=nivel, code=code, layers=list(capas), **{k: v for k, v in extra.items() if v})


def sano(f):
    """El contenido coincide con la huella del nombre"""
    try:
        with open(os.path.join(DATA, f), 'rb') as h:
            return hashlib.sha256(h.read()).hexdigest()[:10] == f.split('.')[-2]
    except OSError:
        return False


def revisar():
    """Compara cada archivo con la huella de su nombre. Lo dañado o perdido sale del índice y se vuelve a hacer."""
    mal = []
    with indice() as i:
        for capa, dias in i['capas'].items():
            for d, r in list(dias.items()):
                rotos = [x for x in versiones(r) if not sano(x['f'])]
                if rotos:
                    mal.append(capa + ' ' + d)
                    del dias[d]
                for x in rotos:
                    if os.path.exists(os.path.join(DATA, x['f'])):
                        os.remove(os.path.join(DATA, x['f']))
    return mal


def podar(dias):
    """Saca del índice lo anterior a `dias` y borra los archivos que ya nadie nombra."""
    lim = (D.datetime.now(D.timezone.utc).date() - D.timedelta(days=dias)).isoformat()
    with indice() as i:
        for g in i['capas'].values():
            for d in [d for d in g if d < lim]:
                del g[d]
        vivos = {x['f'] for g in i['capas'].values() for r in g.values() for x in versiones(r)}
        for c in os.listdir(DATA):
            p = os.path.join(DATA, c)
            if not (len(c) == 8 and c.isdigit()):
                continue          # solo carpetas AAAAMMDD
            for f in os.listdir(p):
                if c + '/' + f not in vivos:
                    os.remove(os.path.join(p, f))
            if not os.listdir(p):
                os.rmdir(p)


def manuales():
    """Avisos escritos a mano en avisos.json. Uno mal escrito se ignora: no puede frenar la publicación."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'avisos.json'), encoding='utf-8') as h:
            lista = json.load(h)
    except OSError:
        return []
    except ValueError as e:
        print('avisos.json no se entiende y se ignora:', str(e)[:200], flush=True)
        return []
    sirve = lambda a: isinstance(a, dict) and isinstance(a.get('text'), dict) and all(isinstance(a['text'].get(x), str) for x in ('es', 'en'))
    nivel = lambda a: a['level'] if a.get('level') in ('info', 'warn', 'error') else 'info'
    lista = lista if isinstance(lista, list) else [lista]
    for k, a in enumerate(lista, 1):
        if not sirve(a):
            print('avisos.json: el aviso %d se ignora, necesita "text" con "es" y "en"' % k, flush=True)
    return [dict(id=str(a.get('id', 'manual-%d' % k)), level=nivel(a), code='manual', layers=[], text=a['text']) for k, a in enumerate(lista) if sirve(a)]


def ventana(capas):
    """(primer día, último día) navegables. Siguen a la capa principal; si se detiene más de 2 días, siguen a la más actualizada:
    que falte una fuente no puede esconder lo nuevo de las otras."""
    dias = sorted({d for g in capas.values() for d in g if 'T' not in d})
    if not dias:
        return '9999', '9999'
    hoy, principal = D.datetime.now(D.timezone.utc).date().isoformat(), max(capas.get(PRINCIPAL, {}), default=None)
    fin = max((d for d in dias if d <= hoy), default=dias[0])
    if principal and 'T' not in principal and (fecha(fin) - fecha(principal)).days <= 2:
        fin = principal
    return (fecha(fin) - D.timedelta(days=VENTANA - 1)).isoformat(), fin


def corridas(capas, pasos):
    """Las últimas corridas completas. Con un archivo por paso, una corrida a medias no se publica."""
    pron = [g for g in capas.values() if any('T' in d for d in g)]
    todas = sorted({d[:13] for g in pron for d in g if 'T' in d})
    entera = lambda c: all(c + '+%03d' % p in g for g in pron for p in pasos) if pasos else all(c in g for g in pron)
    return [c for c in todas if entera(c)][-CORRIDAS:]


def manifiesto(pasos=()):
    """pasos: los que tiene que tener cada corrida, si el pronóstico va en un archivo por paso."""
    i = leer()
    esta = lambda r: all(os.path.exists(os.path.join(DATA, x['f'])) for x in versiones(r))
    capas = {c: {d: r for d, r in sorted(g.items()) if esta(r)} for c, g in sorted(i['capas'].items())}
    (desde, fin), listas = ventana(capas), corridas(capas, pasos)
    if not listas and fin == '9999':
        raise RuntimeError('no hay nada completo que publicar')
    previo = (fecha(desde) - D.timedelta(days=ATRASO)).isoformat() if fin != '9999' else fin
    capas = {c: {d: r for d, r in g.items() if (d[:13] in listas if 'T' in d else d >= previo)} for c, g in capas.items()}
    hay = sorted({d for g in capas.values() for d in g})
    dias = [d for d in hay if 'T' in d] if listas else [d for d in hay if desde <= d <= fin]
    m = dict(v=1, generated=D.datetime.now(D.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'), region=REGION, days=dias, layers=capas,
             notices=[*i['avisos'].values(), *manuales()])
    codec.write(os.path.join(DATA, 'manifest.json'), json.dumps(m, ensure_ascii=False, separators=(',', ':')).encode())
    return m
