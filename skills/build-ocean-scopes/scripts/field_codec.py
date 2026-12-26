#!/usr/bin/env python3
"""Campos livianos para el navegador: grilla regular lon/lat a 8 bits, comprimida. Necesita NumPy.

Formato: gzip( uint32 LE largo de cabecera | cabecera JSON | bandas uint8 )
Cada banda son ny*nx bytes, fila 0 al norte, con diferencia horizontal módulo 256, que comprime mejor.
0 = sin dato; 1..255 = min..max en el espacio transformado (lin, log10 o l20 = ln(1+v/20)).

    python3 field_codec.py info ARCHIVO.bin        cabecera, rango y porcentaje con dato
    python3 field_codec.py demo CARPETA            escribe un campo de prueba

El decodificador para el navegador está en assets/templates/web/src/codec.ts."""
import gzip
import hashlib
import json
import os
import struct
import sys

import numpy as np

FORWARD = {'lin': lambda v: v, 'log10': lambda v: np.log10(np.maximum(v, 1e-6)), 'l20': lambda v: np.log1p(np.maximum(v, 0) / 20)}
INVERSE = {'lin': lambda t: t, 'log10': lambda t: 10**t, 'l20': lambda t: 20 * np.expm1(t)}


def quantize(z, tf='lin', limits=None):
    """z con NaN donde no hay dato. limits: rango físico fijo; si falta, el del propio campo. Lo que queda afuera se recorta y se avisa."""
    t = FORWARD[tf](np.asarray(z, 'f8'))
    ok = np.isfinite(z) & np.isfinite(t)
    if limits:
        lo, hi = (float(x) for x in FORWARD[tf](np.asarray(limits, 'f8')))
        out = int(((t[ok] < lo) | (t[ok] > hi)).sum())
        if out:
            print('aviso: %d celdas fuera de %s, la más alejada vale %.4g' % (out, tuple(limits), max(np.asarray(z)[ok], key=lambda x: abs(FORWARD[tf](np.asarray([x], 'f8'))[0] - (lo + hi) / 2))), flush=True)
    elif ok.any():
        lo, hi = float(t[ok].min()), float(t[ok].max())
    else:
        lo, hi = 0., 1.
    if hi - lo < 1e-9:
        hi = lo + 1e-9
    q = np.zeros(t.shape, 'u1')
    q[ok] = np.round(1 + np.clip((t[ok] - lo) / (hi - lo), 0, 1) * 254).astype('u1')
    return q, lo, hi


def symmetric(*z):
    """(-m, m) que contiene a todos los campos. Para componentes: el cero se conserva exacto y nada se recorta."""
    m = max((float(np.nanmax(np.abs(x))) for x in z if np.isfinite(x).any()), default=1.)
    return -m or -1., m or 1.


def encode(ident, day, lon, lat, bands, **extra):
    """bands: [(nombre, z[lat, lon], tf, limits)]. extra se agrega a la cabecera. Devuelve los bytes comprimidos."""
    lon, lat = np.asarray(lon, 'f8'), np.asarray(lat, 'f8')
    northward = lat[0] < lat[-1]
    if northward:
        lat = lat[::-1]
    dx, dy = (lon[-1] - lon[0]) / (lon.size - 1), (lat[-1] - lat[0]) / (lat.size - 1)
    if np.abs(np.diff(lon) - dx).max() > abs(dx) * .02 or np.abs(np.diff(lat) - dy).max() > abs(dy) * .02:
        raise ValueError('%s: la grilla no es regular; interpola antes de codificar' % ident)
    meta, body = [], b''
    for name, z, tf, limits in bands:
        z = np.ma.filled(np.ma.asarray(z, 'f8'), np.nan)
        if z.shape != (lat.size, lon.size):
            raise ValueError('%s/%s: %s no es %s' % (ident, name, z.shape, (lat.size, lon.size)))
        q, lo, hi = quantize(z[::-1] if northward else z, tf, limits)
        meta.append(dict(name=name, min=round(lo, 7), max=round(hi, 7), tf=tf))
        body += np.diff(q, axis=1, prepend=np.uint8(0)).astype('u1').tobytes()
    head = json.dumps(dict(id=ident, day=day, nx=int(lon.size), ny=int(lat.size), lon0=round(float(lon[0]), 6), lat0=round(float(lat[0]), 6),
                           dlon=round(float(dx), 9), dlat=round(float(dy), 9), bands=meta, **extra), separators=(',', ':')).encode()
    return gzip.compress(struct.pack('<I', len(head)) + head + body, 9, mtime=0) if sys.version_info >= (3, 8) else _gzip(struct.pack('<I', len(head)) + head + body)


def _gzip(b):
    # gzip.compress acepta mtime desde Python 3.8; sin fecha fija la huella cambiaría en cada corrida
    import io
    out = io.BytesIO()
    with gzip.GzipFile(fileobj=out, mode='wb', compresslevel=9, mtime=0) as h:
        h.write(b)
    return out.getvalue()


def decode(b):
    """Inversa de encode: (cabecera, {banda: z[lat de norte a sur, lon]})"""
    b = gzip.decompress(b)
    n = struct.unpack('<I', b[:4])[0]
    head, at, out = json.loads(b[4:4 + n].decode()), 4 + n, {}
    size = head['nx'] * head['ny']
    for k in head['bands']:
        q = np.cumsum(np.frombuffer(b, 'u1', size, at).reshape(head['ny'], head['nx']), axis=1, dtype='u1').astype('f8')
        at += size
        out[k['name']] = np.where(q == 0, np.nan, INVERSE[k['tf']](k['min'] + (q - 1) / 254 * (k['max'] - k['min'])))
    return head, out


def write(path, b):
    """Atómico y a prueba de cortes de luz: queda entero o queda el anterior."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path + '.tmp', 'wb') as h:
        h.write(b)
        h.flush()
        os.fsync(h.fileno())
    os.replace(path + '.tmp', path)


def store(root, folder, name, b, ext='bin'):
    """Escribe con la huella del contenido en el nombre. Devuelve (ruta relativa, bytes)."""
    rel = '%s/%s.%s.%s' % (folder, name, hashlib.sha256(b).hexdigest()[:10], ext)
    path = os.path.join(root, rel)
    if not os.path.exists(path) or os.path.getsize(path) != len(b):
        write(path, b)
    return rel, len(b)


def example(day='2026-01-01', west=-70., south=-58., east=-43., north=-33., step=.25):
    """Un remolino y una corriente inventados, con una esquina sin dato."""
    lon, lat = np.arange(west, east + step / 2, step), np.arange(south, north + step / 2, step)
    x, y = np.meshgrid(lon, lat)
    phase = int(day[-2:]) / 5
    r2 = ((x - (west + east) / 2 - phase) / 3)**2 + ((y - (south + north) / 2) / 2)**2
    u, v = .3 - .5 * (y - (south + north) / 2) / 2 * np.exp(-r2), .1 + .5 * (x - (west + east) / 2 - phase) / 3 * np.exp(-r2)
    land = (x - west) / (east - west) + (north - y) / (north - south) < .35
    return lon, lat, np.where(land, np.nan, u), np.where(land, np.nan, v)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('info', 'demo'):
        sys.exit(__doc__)
    if sys.argv[1] == 'demo':
        lon, lat, u, v = example()
        print(*store(sys.argv[2], '20260101', 'cur', encode('cur', '2026-01-01', lon, lat, [('u', u, 'lin', (-1, 1)), ('v', v, 'lin', (-1, 1))])))
    else:
        with open(sys.argv[2], 'rb') as h:
            head, z = decode(h.read())
        print(json.dumps({k: x for k, x in head.items() if k != 'bands'}))
        for k, x in z.items():
            print('%s: %.4g a %.4g, %.0f %% con dato' % (k, np.nanmin(x), np.nanmax(x), 100 * np.isfinite(x).mean()) if np.isfinite(x).any() else k + ': sin datos')
