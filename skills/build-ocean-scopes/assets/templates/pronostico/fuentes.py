"""Qué se baja y cómo: viento a 10 m, ráfaga y presión a nivel del mar de GFS. Es el archivo que cambia en cada plataforma."""
import datetime as D
import almacen, codec, gfs

# aviso y error: horas desde el inicio de la corrida a partir de las cuales la web lo dice. minutos: tope de la descarga
FUENTES = {
    'gfs': dict(nombre='NOAA GFS 0,25°', capas=['wind', 'gust', 'pmsl'], aviso=15, error=24, minutos=40),
}
# último paso = horizonte prometido + demora de la fuente + un ciclo + separación de cron. Para 48 h con GFS: 60
HORAS = list(range(0, 61, 3))
# True: un archivo por capa con toda la corrida. Conviene hasta unos 150 KB por corrida. Más pesado: False, y la web baja paso a paso
JUNTOS = True
PASOS = () if JUNTOS else HORAS


def bandas(paso, z):
    """{capa: bandas} de un paso. El nombre de cada banda termina en +PPP"""
    p = '+%03d' % paso
    return {
        'wind': [('u' + p, z['u'], 'lin', (-50, 50)), ('v' + p, z['v'], 'lin', (-50, 50))],
        # el modelo puede dar una ráfaga menor que el viento medio: se muestra la mayor de las dos
        'gust': [('gust' + p, codec.np.maximum(z['gust'], codec.np.hypot(z['u'], z['v'])), 'lin', (0, 70))],
        'pmsl': [('pmsl' + p, z['pmsl'] / 100, 'lin', (940, 1060))],
    }


def bajar(fuente, dias):
    """Corre en un proceso aparte, que se puede cortar. La corrida se registra cuando está completa."""
    inicio = gfs.ultima(HORAS[-1])
    clave, capas = inicio.strftime('%Y-%m-%dT%H'), FUENTES[fuente]['capas']
    clave_de = lambda paso: clave + '+%03d' % paso
    falta = [h for h in HORAS if not all(almacen.tiene(c, clave if JUNTOS else clave_de(h)) for c in capas)]
    juntas = {c: [] for c in capas}
    for paso, (lon, lat, z) in gfs.corrida(inicio, falta, almacen.REGION):
        for capa, b in bandas(paso, z).items():
            if JUNTOS:
                juntas[capa] += b
            else:
                almacen.agregar(capa, clave_de(paso), lon, lat, b)
    for capa, b in juntas.items():
        if b:
            almacen.agregar(capa, clave, lon, lat, b)
    print(clave, '%d pasos nuevos' % len(falta), flush=True)
