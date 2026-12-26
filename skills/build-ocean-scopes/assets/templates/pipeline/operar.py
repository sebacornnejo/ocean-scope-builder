"""Corrida completa. La lanza cron por medio de diario.sh; no necesita a nadie mirando.

    python operar.py [--dias 15] [--sin-publicar]

Cada fuente se trata por separado: si una falla queda su aviso en la web, se sigue con las demás y se publica igual con lo último
bueno. Lo que ya está no se repite, así que correrla varias veces por día solo agrega lo que falta."""
import argparse, datetime as D, os, signal, subprocess, sys, time, traceback
import almacen, fuentes

AQUI = os.path.dirname(os.path.abspath(__file__))
GUARDAR = 30                                   # días como máximo en el servidor
fallas = []
vivos = set()


def decir(*t):
    print(D.datetime.now(D.timezone.utc).strftime('%H:%M:%SZ'), *t, flush=True)


def matar(p):
    """Al programa y a todo lo que haya lanzado."""
    try:
        os.killpg(p.pid, signal.SIGKILL)
    except ProcessLookupError:
        pass


def correr(cmd, minutos):
    """Corre un programa con un tiempo máximo y devuelve lo que escribió."""
    nombre = os.path.basename(cmd[1] if len(cmd) > 1 else cmd[0])
    p = subprocess.Popen(cmd, cwd=AQUI, universal_newlines=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, start_new_session=True)
    vivos.add(p)
    try:
        texto, _ = p.communicate(timeout=minutos * 60)
    except subprocess.TimeoutExpired:
        matar(p)
        raise RuntimeError('%s: cortado a los %g min. Lo último que escribió: %s' % (nombre, minutos, p.communicate()[0][-300:]))
    finally:
        vivos.discard(p)
    if p.returncode:
        raise RuntimeError('%s terminó con %d: %s' % (nombre, p.returncode, texto[-600:]))
    return texto.splitlines()


def traer(fuente, dias):
    """fuentes.bajar() con un tiempo máximo, y el aviso que corresponda."""
    c, fallo = fuentes.FUENTES[fuente], None
    try:
        for l in correr([sys.executable, os.path.join(AQUI, 'operar.py'), '--fuente', fuente, '--dias', str(dias)], c['minutos']):
            decir(l)
    except Exception as e:
        fallo = e
    for capa in c['capas']:
        ultimo = max(almacen.leer()['capas'].get(capa, {}), default=None)
        edad = almacen.horas(ultimo) if ultimo else None
        clave = fuente + '-' + capa
        if ultimo is None:
            almacen.avisar(clave, 'missing', [capa], 'error', c['nombre'])
        elif edad > c['aviso']:
            almacen.avisar(clave, 'download' if fallo else 'stale', [capa], 'error' if edad > c['error'] else 'warn', c['nombre'], ultimo)
        else:
            almacen.avisar(clave)
    if fallo:
        raise fallo


def podar_registros(dias=30):
    carpeta = os.path.join(AQUI, '..', 'registro')
    for f in os.listdir(carpeta) if os.path.isdir(carpeta) else []:
        p = os.path.join(carpeta, f)
        if f.endswith('.log') and time.time() - os.path.getmtime(p) > dias * 86400:
            os.remove(p)


def paso(nombre, fn, *a):
    try:
        return fn(*a)
    except Exception as e:
        decir(nombre + ': FALLÓ', repr(e)[:700])
        traceback.print_exc(limit=2)
        fallas.append(nombre)


def terminar(*_):
    for p in list(vivos):
        matar(p)
    decir('cortado desde afuera')
    os._exit(143)


def main():
    p = argparse.ArgumentParser()
    p.add_argument('--dias', type=int, default=15)
    p.add_argument('--fuente', choices=fuentes.FUENTES)
    p.add_argument('--sin-publicar', action='store_true')
    a = p.parse_args()
    if a.fuente:
        return fuentes.bajar(a.fuente, a.dias)
    signal.signal(signal.SIGTERM, terminar)
    t0 = time.time()
    # después de un apagón: lo que no coincide con su huella se rehace
    mal = paso('revisión', almacen.revisar)
    if mal:
        decir('dañados, se rehacen:', ', '.join(mal[:12]))
    for f in fuentes.FUENTES:
        paso(f, traer, f, a.dias)
    paso('poda', almacen.podar, GUARDAR)
    paso('registros', podar_registros)
    m = paso('manifiesto', almacen.manifiesto, fuentes.PASOS)
    if m:
        decir('%d fechas hasta %s; avisos: %s' % (len(m['days']), m['days'][-1], [n['id'] for n in m['notices']] or 'ninguno'))
    if m and not a.sin_publicar:
        paso('publicación', lambda: [decir('publicar:', l) for l in correr(['bash', os.path.join(AQUI, 'publicar.sh')], 45)])
    decir('fin en %.1f min; %s' % ((time.time() - t0) / 60, 'con fallas en ' + ', '.join(fallas) if fallas else 'todo bien'))
    return bool(fallas)


if __name__ == '__main__':
    sys.exit(main())
