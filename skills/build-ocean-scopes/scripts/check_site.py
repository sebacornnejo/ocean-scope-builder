#!/usr/bin/env python3
"""Comprueba desde afuera que una web publicada está completa y al día.

    python3 check_site.py https://USUARIO.github.io/PROYECTO/ [--max-age-hours 36] [--max-data-age-hours 96] [--build dist] [--all]

Lee data/manifest.json (formato de assets/templates/web/src/contract.ts), baja los archivos del último día de cada capa y
compara su tamaño con el anunciado. --all revisa todos. --build compara index.html con la compilación local.
--max-age-hours mide desde la última corrida del servidor. --max-data-age-hours mide desde el dato más nuevo (00 UTC de su día, o el inicio
de la corrida del pronóstico): publicar hace un minuto un dato de la semana pasada también es una falla.
Sin manifiesto solo revisa la página y sus recursos. Código 1 si algo falla. Sin dependencias."""
import argparse
import concurrent.futures
import datetime as D
import http.client
import json
import os
import random
import re
import sys
import urllib.error
import urllib.parse
import urllib.request

AGENT = {'User-Agent': 'comprobacion-web/1', 'Cache-Control': 'no-cache'}


def get(url, tries=3):
    for k in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or k == tries - 1:
                raise
        except (OSError, http.client.HTTPException) as e:          # sin red, o una respuesta cortada a la mitad
            if k == tries - 1:
                raise OSError(repr(e))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('url')
    p.add_argument('--max-age-hours', type=float, default=36)
    p.add_argument('--max-data-age-hours', type=float, default=96)
    p.add_argument('--build')
    p.add_argument('--all', action='store_true')
    a = p.parse_args(argv)
    web, bad = a.url.split('#')[0].rstrip('/') + '/', []

    def check(ok, what, detail=''):
        print(('ok    ' if ok else 'FALLA ') + what + ('' if ok or not detail else ' -> ' + str(detail)[:200]))
        if not ok:
            bad.append(what)

    def size(ref):
        try:
            return len(get(web + 'data/' + ref['f'])) == ref['b']
        except OSError:
            return False

    stamp = '?t=%d' % random.randrange(10**9)
    try:
        page = get(web + stamp)
    except OSError as e:
        check(False, 'la página responde', e)
        return 1
    check(True, 'la página responde')
    if a.build:
        with open(os.path.join(a.build, 'index.html'), 'rb') as h:
            check(h.read() == page, 'la página publicada es la compilación local')
    # todo lo que la página carga de su propio sitio, con ruta relativa o absoluta
    tags = re.findall(r'<(?:script|link|img|source)\b[^>]*?\b(?:src|href)=["\']?([^"\'\s>]+)', page.decode('utf-8', 'replace'), re.I)
    urls = {urllib.parse.urljoin(web, f) for f in tags if not f.startswith('data:')}
    for f in sorted(u for u in urls if urllib.parse.urlsplit(u).netloc == urllib.parse.urlsplit(web).netloc):
        try:
            get(f)
            ok = True
        except OSError:
            ok = False
        check(ok, 'recurso ' + f)
    try:
        m = json.loads(get(web + 'data/manifest.json' + stamp).decode())
    except urllib.error.HTTPError as e:
        if e.code != 404:
            check(False, 'manifiesto legible', e)
        else:
            print('      sin data/manifest.json: solo se revisó la página')
        m = None
    except (OSError, ValueError) as e:
        check(False, 'manifiesto legible', e)
        m = None
    if m:
        made = D.datetime.strptime(m['generated'], '%Y-%m-%dT%H:%M:%SZ').replace(tzinfo=D.timezone.utc)
        age = (D.datetime.now(D.timezone.utc) - made).total_seconds() / 3600
        check(age <= a.max_age_hours, 'última corrida del servidor hace %.1f h' % age, 'máximo %g h' % a.max_age_hours)
        last = max(m.get('days') or ['1970-01-01'])
        start = D.datetime.strptime(last[:13] if 'T' in last else last + 'T00', '%Y-%m-%dT%H').replace(tzinfo=D.timezone.utc)
        old = (D.datetime.now(D.timezone.utc) - start).total_seconds() / 3600
        check(old <= a.max_data_age_hours, 'dato más nuevo: %s, hace %.0f h' % (last, old), 'máximo %g h' % a.max_data_age_hours)
        refs = {}
        for name, days in m.get('layers', {}).items():
            for day in (sorted(days) if a.all else [max(days)] if days else []):
                refs['%s %s' % (name, day)] = days[day]
        with concurrent.futures.ThreadPoolExecutor(6) as ex:
            for name, ok in zip(refs, ex.map(size, refs.values())):
                check(ok, 'archivo ' + name, refs[name]['f'])
        for n in m.get('notices', []):
            print('      aviso: %s (%s, %s)' % (n.get('id'), n.get('level'), n.get('code')))
            # una fuente caída cuenta aunque el aviso todavía sea leve: es lo único que avisa a quien mantiene
            if n.get('code') != 'manual' and (n.get('level') == 'error' or n.get('code') in ('download', 'compute', 'missing')):
                bad.append('fuente con problemas')
    print('%d fallas' % len(bad) if bad else 'todo bien')
    return bool(bad)


if __name__ == '__main__':
    sys.exit(main())
