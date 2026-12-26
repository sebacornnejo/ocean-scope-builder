#!/usr/bin/env python3
"""Crea el esqueleto de una plataforma: contrato, encargo, datos, publicación y vigilancia.

    python3 scaffold.py --name "Pampero Scope" --slug pampero-scope --owner USUARIO --region -65 -45 -50 -30 DESTINO [--forecast] [--requests]

--region    oeste sur este norte
--owner     usuario de GitHub; si todavía no existe, déjalo afuera y cambia TU-USUARIO en los archivos cuando lo tengas
--zone      zona horaria de la campaña, por ejemplo America/Argentina/Cordoba; por defecto UTC
--forecast  pronóstico por corridas, con un lector de GFS que funciona, en lugar del campo diario de prueba
--requests  agrega las reglas y el contrato de una plataforma con cálculos a pedido
--email     correo de los commits; por defecto USUARIO@users.noreply.github.com

La carpeta de destino tiene que estar vacía o no existir. Sin dependencias; el esqueleto necesita NumPy."""
import argparse
import os
import re
import shutil
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = os.path.join(HERE, '..', 'assets', 'templates')
PLACES = {'gitignore': '.gitignore', 'pedidos/reglas.json': 'reglas.json', 'pedidos/PEDIDOS.md': 'docs/PEDIDOS.md'}
FORECAST = {'pronostico/fuentes.py': 'pipeline/fuentes.py', 'pronostico/gfs.py': 'pipeline/gfs.py'}
# horarios y topes. MAX_AGE: horas desde la última corrida del servidor. MAX_DATA_AGE: horas desde el dato más nuevo
DAILY = dict(CRON='30 4,12,20 * * *', CATCHUP='600', LIMIT='7h', CHECK='17 13 * * *', MAX_AGE='36', MAX_DATA_AGE='96', LAYERS="'cur'")
CYCLES = dict(CRON='20 4,10,16,22 * * *', CATCHUP='420', LIMIT='2h', CHECK='17 1,7,13,19 * * *', MAX_AGE='12', MAX_DATA_AGE='15', LAYERS="'wind' | 'gust' | 'pmsl'")
TOOLS = {'field_codec.py': 'pipeline/codec.py', 'check_release.py': 'pipeline/revisar.py', 'check_site.py': 'pipeline/comprobar_web.py'}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('dest')
    p.add_argument('--name', required=True)
    p.add_argument('--slug', required=True)
    p.add_argument('--owner', default='TU-USUARIO')
    p.add_argument('--zone', default='UTC')
    p.add_argument('--region', nargs=4, type=float, required=True, metavar=('W', 'S', 'E', 'N'))
    p.add_argument('--forecast', action='store_true')
    p.add_argument('--requests', action='store_true')
    p.add_argument('--email')
    a = p.parse_args(argv)
    west, south, east, north = a.region
    if not re.fullmatch(r'[a-z0-9]+(-[a-z0-9]+)*', a.slug):
        p.error('--slug: solo minúsculas, números y guiones')
    if not re.fullmatch(r'[A-Za-z0-9]+(-[A-Za-z0-9]+)*', a.owner):
        p.error('--owner: el usuario u organización de GitHub')
    if not re.fullmatch(r'UTC|[A-Z][A-Za-z_]+(/[A-Za-z_-]+){1,2}', a.zone):
        p.error('--zone: nombre de la base de zonas horarias, como America/Santiago')
    if '\n' in a.name or '"' in a.name:
        p.error('--name: una sola línea, sin comillas dobles')
    if not (-180 <= west < east <= 180 and -90 <= south < north <= 90):
        p.error('--region: oeste sur este norte, en grados; oeste < este y sur < norte. Si cruza el antimeridiano hay que adaptar el mapa')
    if os.path.isdir(a.dest) and os.listdir(a.dest):
        p.error('la carpeta de destino no está vacía: ' + a.dest)
    values = dict(NAME=a.name, SLUG=a.slug, OWNER=a.owner, KEY=a.slug.replace('-', '_'), EMAIL=a.email or a.owner + '@users.noreply.github.com',
                  REGION='[%s]' % ', '.join('%g' % x for x in a.region), ZONE=a.zone, **(CYCLES if a.forecast else DAILY))
    made = []

    def put(source, rel):
        target = os.path.join(a.dest, rel)
        os.makedirs(os.path.dirname(target) or '.', exist_ok=True)
        with open(source, encoding='utf-8') as h:
            text = re.sub(r'\{\{([A-Z_]+)\}\}', lambda m: values[m.group(1)], h.read())
        with open(target, 'w', encoding='utf-8', newline='\n') as h:
            h.write(text)
        shutil.copymode(source, target)
        if rel.endswith('.sh'):
            os.chmod(target, 0o755)
        made.append(rel)

    for folder, _, files in os.walk(TEMPLATES):
        for f in sorted(files):
            rel = os.path.relpath(os.path.join(folder, f), TEMPLATES).replace(os.sep, '/')
            if rel.startswith('pedidos/') and not a.requests:
                continue
            if rel.startswith('pronostico/') or (a.forecast and rel in FORECAST.values()):
                continue
            put(os.path.join(folder, f), PLACES.get(rel, rel))
    for source, rel in FORECAST.items() if a.forecast else ():
        put(os.path.join(TEMPLATES, source), rel)
    for f, rel in TOOLS.items():
        put(os.path.join(HERE, f), rel)
    print('\n'.join(sorted(made)))
    print('\n%d archivos en %s\nSigue: completa docs/BRIEF.md y docs/CONTRATO.md, pon tus datos en pipeline/fuentes.py, prueba `python3 pipeline/operar.py --sin-publicar` y crea la clave de publicación (references/github.md).' % (len(made), a.dest))


if __name__ == '__main__':
    sys.exit(main())
