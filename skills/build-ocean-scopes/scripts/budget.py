#!/usr/bin/env python3
"""Presupuesto de una plataforma antes de construirla: cuánto espera quien navega y cuánto ocupa la publicación.

    python3 budget.py --app-kb 480 --view cur=37 adt=13 --extra sst=60 chl=155 --days 15 --keep 30 --kbps 128 512 2000

--view   capas que se bajan al abrir, en KB por día ya comprimidos   --extra  capas que se bajan a pedido
--days   días navegables   --keep  días guardados   --kbps  velocidades de enlace para estimar la espera
--runs   publicaciones por día   --visits  visitas por mes, para el tráfico"""
import argparse
import sys

PAGES_SITE_MB, PAGES_MONTH_GB, PAGES_BUILDS_HOUR = 1000, 100, 10


def pairs(items):
    out = {}
    for x in items:
        name, _, kb = x.partition('=')
        try:
            out[name] = float(kb)
        except ValueError:
            raise argparse.ArgumentTypeError('se esperaba nombre=KB: ' + x)
    return out


def plan(app, view, extra, days, keep, kbps, visits):
    first = app + sum(view.values())
    every = sum(view.values()) + sum(extra.values())
    return dict(first=first, step=sum(view.values()), play=sum(view.values()) * max(0, days - 1), site=(app + every * days) / 1000, store=every * keep / 1000,
                month=visits * (first + sum(extra.values())) / 1e6, wait={k: first * 8 / k for k in kbps})


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('--app-kb', type=float, required=True)
    p.add_argument('--view', nargs='+', default=[])
    p.add_argument('--extra', nargs='+', default=[])
    p.add_argument('--days', type=int, default=15)
    p.add_argument('--keep', type=int, default=30)
    p.add_argument('--kbps', nargs='+', type=float, default=[128, 512, 2000])
    p.add_argument('--runs', type=int, default=3)
    p.add_argument('--visits', type=int, default=100)
    a = p.parse_args(argv)
    try:
        r = plan(a.app_kb, pairs(a.view), pairs(a.extra), a.days, a.keep, a.kbps, a.visits)
    except argparse.ArgumentTypeError as e:
        p.error(str(e))
    print('Primera visita       %8.0f KB' % r['first'])
    for k, s in r['wait'].items():
        print('  a %5g kbit/s       %8.0f s%s' % (k, s, '   <- larga: aligera lo que se baja al abrir' if s > 60 else ''))
    print('Cada día nuevo       %8.0f KB' % r['step'])
    print('Reproducir %2d días   %8.0f KB   (avisar el peso antes de bajarlo)' % (a.days, r['play']))
    print('Sitio publicado      %8.1f MB   de %d' % (r['site'], PAGES_SITE_MB))
    print('Guardado en servidor %8.1f MB   para %d días' % (r['store'], a.keep))
    print('Tráfico al mes       %8.2f GB   de %d, si cada visita abre todo un día' % (r['month'], PAGES_MONTH_GB))
    over = r['site'] > PAGES_SITE_MB * .7 or r['month'] > PAGES_MONTH_GB * .7 or a.runs * 2 > PAGES_BUILDS_HOUR * 24
    print('Cerca del límite de GitHub Pages: reduce días, resolución o capas' if over else 'Entra con margen en GitHub Pages')
    return bool(over)


if __name__ == '__main__':
    sys.exit(main())
