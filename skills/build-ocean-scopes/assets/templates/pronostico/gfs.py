"""GFS 0,25° recortado a la región. Lee el índice .idx y baja con Range solo los mensajes que se usan. Sin cuenta. Necesita NumPy y eccodes."""
import concurrent.futures as F, datetime as D, time, urllib.error, urllib.request as U
import numpy as np

ESPEJOS = ['https://noaa-gfs-bdp-pds.s3.amazonaws.com', 'https://storage.googleapis.com/global-forecast-system']
CICLO = 6                                                     # horas entre corridas
MENSAJES = {'u': ':UGRD:10 m above ground:', 'v': ':VGRD:10 m above ground:', 'gust': ':GUST:surface:', 'pmsl': ':PRMSL:mean sea level:'}


def ruta(inicio, paso):
    return '/gfs.%s/atmos/gfs.t%sz.pgrb2.0p25.f%03d' % (inicio.strftime('%Y%m%d/%H'), inicio.strftime('%H'), paso)


def pedir(ruta, rango=None):
    """Tres intentos, alternando espejo. Un 404 en todos significa que todavía no existe."""
    for k in range(3):
        faltan = 0
        for base in ESPEJOS:
            try:
                with U.urlopen(U.Request(base + ruta, headers={'Range': 'bytes=' + rango} if rango else {}), timeout=60) as r:
                    if rango and r.status != 206:
                        raise OSError('el servidor ignoró Range')      # si no, bajaría medio giga
                    return r.read()
            except OSError as e:
                error = e
                faltan += isinstance(e, urllib.error.HTTPError) and e.code == 404
        if faltan == len(ESPEJOS):
            raise FileNotFoundError(ruta)
        time.sleep(2 * 3**k)
    raise OSError('%s: %s' % (ruta, type(error).__name__))


def ultima(paso, ahora=None):
    """Inicio de la corrida más nueva que ya publicó ese paso."""
    t = ahora or D.datetime.now(D.timezone.utc)
    t = t.replace(hour=t.hour // CICLO * CICLO, minute=0, second=0, microsecond=0)
    for _ in range(5):
        try:
            pedir(ruta(t, paso) + '.idx')
            return t
        except FileNotFoundError:
            t -= D.timedelta(hours=CICLO)
    raise RuntimeError('GFS: ninguna corrida completa en 30 h')


def mensaje(b, valido, region):
    """(lon, lat, z) de un mensaje GRIB2, recortado. Comprueba la hora de validez en el propio archivo."""
    import eccodes as ec
    if b[:4] != b'GRIB' or b[-4:] != b'7777':
        raise ValueError('mensaje GRIB cortado')
    g = ec.codes_new_from_message(b)
    try:
        x = lambda k: ec.codes_get(g, k)
        vale = D.datetime.strptime('%d%04d' % (x('validityDate'), x('validityTime')), '%Y%m%d%H%M').replace(tzinfo=D.timezone.utc)
        if vale != valido:
            raise ValueError('la validez no corresponde: %s' % vale)
        if x('uvRelativeToGrid'):
            raise ValueError('componentes alineadas con la grilla: hay que girarlas')
        lon = x('longitudeOfFirstGridPointInDegrees') + np.arange(x('Ni')) * x('iDirectionIncrementInDegrees')
        lat = x('latitudeOfFirstGridPointInDegrees') - np.arange(x('Nj')) * x('jDirectionIncrementInDegrees')
        z = ec.codes_get_values(g).reshape(lat.size, lon.size)
    finally:
        ec.codes_release(g)
    return recortar(lon, lat, z, region)


def recortar(lon, lat, z, region):
    oeste, sur, este, norte = region
    lon = (np.asarray(lon) + 180) % 360 - 180             # de 0..360 a -180..180, también si la caja cruza Greenwich
    i = np.where((lon >= oeste) & (lon <= este))[0]
    i, j = i[np.argsort(lon[i])], np.where((lat >= sur) & (lat <= norte))[0]
    return lon[i], lat[j], z[np.ix_(j, i)]


def un_paso(inicio, paso, region):
    """(lon, lat, {variable: z[lat, lon]}) en m/s y Pa"""
    r = ruta(inicio, paso)
    indice = pedir(r + '.idx').decode().splitlines()
    desde = [int(l.split(':')[1]) for l in indice]
    out = {}
    for k, patron in MENSAJES.items():
        n = [i for i, l in enumerate(indice) if patron in l]
        if len(n) != 1:
            raise ValueError('%s aparece %d veces en el índice' % (k, len(n)))
        fin = str(desde[n[0] + 1] - 1) if n[0] + 1 < len(desde) else ''
        lon, lat, out[k] = mensaje(pedir(r, '%d-%s' % (desde[n[0]], fin)), inicio + D.timedelta(hours=paso), region)
    return lon, lat, out


def corrida(inicio, pasos, region):
    """[(paso, (lon, lat, variables))], de a cuatro descargas"""
    with F.ThreadPoolExecutor(4) as ex:
        yield from zip(pasos, ex.map(lambda p: un_paso(inicio, p, region), pasos))
