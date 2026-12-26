"""Qué se baja y cómo. Es el archivo que cambia en cada plataforma: esto inventa un campo diario de prueba."""
import datetime as D
import almacen, codec

# aviso y error: horas desde la fecha del último dato (00 UTC de ese día) a partir de las cuales la web lo dice. minutos: tope de la descarga
FUENTES = {
    'ejemplo': dict(nombre='Fuente de ejemplo', capas=['cur'], aviso=96, error=192, minutos=10),
}
PASOS = ()                                     # solo en pronósticos con un archivo por paso


def bajar(fuente, dias):
    """Corre en un proceso aparte, que se puede cortar. Lo que ya está no se repite."""
    ultimo = D.datetime.now(D.timezone.utc).date() - D.timedelta(days=1)
    for k in range(dias):
        dia = (ultimo - D.timedelta(days=k)).isoformat()
        if not almacen.tiene('cur', dia):
            lon, lat, u, v = codec.example(dia, *almacen.REGION)
            lim = codec.symmetric(u, v)
            almacen.agregar('cur', dia, lon, lat, [('u', u, 'lin', lim), ('v', v, 'lin', lim)])
            print('cur', dia, 'listo', flush=True)
