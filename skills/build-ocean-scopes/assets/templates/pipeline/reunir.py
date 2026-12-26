"""Copia a la carpeta de publicación solo los archivos que nombra el manifiesto.

    reunir.py almacen/data destino/data [publicacion_anterior/data]

Los que nombraba el manifiesto anterior también quedan: una página que ya estaba abierta los sigue pidiendo."""
import json, os, re, shutil, sys

origen, destino = sys.argv[1:3]
antes = sys.argv[3] if len(sys.argv) > 3 else None


def nombra(carpeta):
    with open(carpeta + '/manifest.json', encoding='utf-8') as h:
        m = json.load(h)
    refs = [r for dias in m['layers'].values() for r in dias.values()] + list(m.get('fixed', {}).values())
    return {x['f'] for r in refs for x in (r, r.get('hd')) if x}


quiero = {f: origen for f in nombra(origen)}
try:
    if antes:
        quiero.update({f: antes for f in nombra(antes) if f not in quiero and os.path.exists(os.path.join(antes, f))})
except (OSError, ValueError, KeyError):
    pass          # primera publicación, o la anterior quedó a medias
total = 0
for f, base in sorted(quiero.items()):
    if not re.fullmatch(r'[a-z0-9]+/[a-z0-9-]+\.[0-9a-f]{10}\.bin', f):
        sys.exit('Nombre inesperado: ' + f)
    s, d = os.path.join(base, f), os.path.join(destino, f)
    with open(s, 'rb') as h:
        if h.read(2) != b'\x1f\x8b':
            sys.exit(f + ' no es un campo comprimido')
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copyfile(s, d)
    total += os.path.getsize(s)
os.makedirs(destino, exist_ok=True)
shutil.copyfile(origen + '/manifest.json', destino + '/manifest.json')
print('%d campos, %.1f MB' % (len(quiero), total / 1e6))
