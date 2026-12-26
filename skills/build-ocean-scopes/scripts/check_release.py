#!/usr/bin/env python3
"""Busca credenciales y datos privados antes de publicar. Nunca muestra lo que encuentra, solo dónde.

    python3 check_release.py CARPETA [--history] [--dist] [--deny ARCHIVO] [--secret ARCHIVO] [--allow-email REGEX] [--max-mb 900]

--history  revisa también todos los commits del repositorio
--dist     además exige lo que necesita una web publicada: index.html, tipos conocidos y nada pedido a terceros
--deny     archivo guardado FUERA del repositorio con palabras reservadas, una por línea (nombre del servidor, usuario, dominio)
--secret   archivo con una clave real: busca ese valor exacto. Una clave al azar no se parece a ningún patrón. Se puede repetir

Sale con código 1 si hay algo que revisar. Sin dependencias; Python 3.7 o posterior."""
import argparse
import json
import os
import re
import subprocess
import sys

RULES = {
    'clave privada': r'BEGIN [A-Z ]*PRIVATE ' + 'KEY',
    'token de GitHub': r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})',
    'clave de AWS': r'\bAKIA[0-9A-Z]{16}\b',
    'cabecera con token': r'\bBearer\s+[A-Za-z0-9._~+/-]{20,}',
    'contraseña escrita': r'(?i)\b(?:password|passwd|contrase(?:ñ|n)a|client_secret|api_?key|secret_?key|access_?token)\b["\']?\s*[:=]\s*["\'](?=[^"\']*\d)[^"\'\s{}$<>]{6,}["\']',
    'clave larga escrita': r'(?i)\b[a-z_]*(?:key|token|secret|clave)\b["\']?\s*[:=]\s*["\'](?:[0-9a-f]{32,}|[A-Za-z0-9+/_-]{40,}={0,2})["\']',
    'línea de netrc': r'(?i)\bmachine\s+\S+\s+login\s+\S+\s+pass' + r'word\s+\S+',
    'dirección con usuario y clave': r'\bhttps?://[^/\s:@"\']+:[^/\s:@"\']+@',
    'ruta del servidor': r'/(?:home|Users)/(?!user\b|usuario\b|runner\b)[A-Za-z0-9._-]+',
}
EMAIL = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}\b')
ALLOWED_EMAIL = r'@users\.noreply\.github\.com$|^noreply@github\.com$|^git@|@example\.(?:com|org)$|\.(?:png|jpe?g|webp|svg|gif|ico|css|m?js)$'
BAD_NAMES = re.compile(r'(?i)(?:^|/)(?:\.env(?!\.(?:production|example|sample)$)(?:\..+)?|\.netrc|_netrc|id_(?:rsa|ed25519|ecdsa)|.+\.(?:pem|key|ovpn|p12|pfx|kdbx)|.*credentials.*\.(?:json|txt|ini))$')
BINARY = re.compile(r'(?i)\.(?:bin|woff2?|webp|png|jpe?g|gif|ico|pdf|nc|npy|npz|gz|zip)$')
# Vite copia en la página lo que empieza con VITE_: es público por definición, y nada más puede ir en ese archivo
PUBLIC_ENV = re.compile(r'(?:^|/)\.env\.production$')
WEB_TYPES = re.compile(r'(?i)\.(?:html|js|mjs|css|json|bin|woff2|svg|webp|png|jpg|ico|txt|xml|webmanifest|nojekyll)$')
THIRD_PARTY = re.compile(r'<(?:script|link|img|iframe|source)\b[^>]*?\b(?:src|href)=["\']?https?://|@import\s+(?:url\()?["\']?https?://|url\(["\']?https?://', re.I)
# enlaces que describen la página, no recursos que se descargan
META_LINK = re.compile(r'<link\b[^>]*rel=["\'](?:canonical|alternate|me|author|license)["\'][^>]*>', re.I)
SKIP = {'.git', 'node_modules', '__pycache__', '.venv'}


def scan_line(line, rules, allowed):
    for name, rule in rules:
        if rule.search(line):
            yield name
    if any(not allowed.search(m) for m in EMAIL.findall(line)):
        yield 'correo personal'


def files_of(root):
    if os.path.isfile(root):
        yield root
        return
    for folder, names, files in os.walk(root):
        names[:] = sorted(n for n in names if n not in SKIP)
        for f in sorted(files):
            yield os.path.join(folder, f)


def scan_tree(root, rules, allowed):
    for path in files_of(root):
        rel = os.path.relpath(path, root) if os.path.isdir(root) else path
        if BAD_NAMES.search(rel.replace(os.sep, '/')):
            yield rel, 0, 'archivo que no debe publicarse'
        if BINARY.search(rel):
            continue
        try:
            with open(path, encoding='utf-8', errors='replace') as h:
                public = PUBLIC_ENV.search(rel.replace(os.sep, '/'))
                for n, line in enumerate(h, 1):
                    if public and line.strip() and not line.startswith(('#', 'VITE_')):
                        yield rel, n, 'variable que no es pública (solo VITE_)'
                    for name in scan_line(line, rules, allowed):
                        yield rel, n, name
        except OSError as e:
            yield rel, 0, 'no se pudo leer (%s)' % type(e).__name__


def scan_history(root, rules, allowed):
    cmd = ['git', '-C', root, 'log', '--all', '-p', '--no-color', '--format=commit %h%nautor %ae%nfirma %ce%n%B']
    commit, seen = '?', set()
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as p:
        for raw in p.stdout:
            line = raw.decode('utf-8', 'replace')
            if line.startswith('commit '):
                commit = line.split()[1]
            if line.startswith('+++ b/') and BAD_NAMES.search(line[6:].strip()):
                yield 'commit ' + commit, 0, 'archivo que no debe publicarse'
            for name in scan_line(line, rules, allowed):
                if (commit, name) not in seen:
                    seen.add((commit, name))
                    yield 'commit ' + commit, 0, name
    if p.returncode:
        yield root, 0, 'no se pudo leer la historia de git'


def scan_dist(root, max_mb):
    if not os.path.isfile(os.path.join(root, 'index.html')):
        yield 'index.html', 0, 'falta la página principal'
    total = 0
    for path in files_of(root):
        rel = os.path.relpath(path, root)
        total += os.path.getsize(path)
        if not WEB_TYPES.search(rel):
            yield rel, 0, 'tipo de archivo inesperado'
        if rel.endswith(('.html', '.css')):
            with open(path, encoding='utf-8', errors='replace') as h:
                text = META_LINK.sub('', h.read())
            if THIRD_PARTY.search(text):
                yield rel, 0, 'pide un recurso a otro dominio'
            if rel == 'index.html' and 'Content-Security-Policy' not in text:
                yield rel, 0, 'sin política de seguridad de contenido'
    if total > max_mb * 1e6:
        yield '.', 0, 'pesa %.0f MB (máximo %d)' % (total / 1e6, max_mb)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument('path')
    p.add_argument('--history', action='store_true')
    p.add_argument('--dist', action='store_true')
    p.add_argument('--deny')
    p.add_argument('--secret', action='append', default=[])
    p.add_argument('--allow-email', default='')
    p.add_argument('--max-mb', type=int, default=900)
    a = p.parse_args(argv)
    if not os.path.exists(a.path):
        p.error('no existe: ' + a.path)
    rules = [(name, re.compile(r)) for name, r in RULES.items()]
    if a.deny:
        if os.path.abspath(a.deny).startswith(os.path.abspath(a.path) + os.sep):
            p.error('la lista de palabras reservadas tiene que estar fuera de la carpeta que se publica')
        with open(a.deny, encoding='utf-8') as h:
            words = [w.strip() for w in h if w.strip() and not w.startswith('#')]
        rules += [('palabra reservada n.º %d de la lista' % k, re.compile(re.escape(w), re.I)) for k, w in enumerate(words, 1)]
    for k, path in enumerate(a.secret, 1):
        with open(path, encoding='utf-8') as h:
            value = h.read().strip()
        try:                                  # en un JSON, cada texto largo que no sea una dirección
            values = [v for v in json.loads(value).values() if isinstance(v, str) and len(v) >= 16 and not v.startswith('http')]
        except (ValueError, AttributeError):
            values = [value]
        if not values or min(map(len, values)) < 8:
            p.error('--secret: el archivo n.º %d no tiene una clave de al menos 8 caracteres' % k)
        rules += [('el valor de la clave n.º %d' % k, re.compile(re.escape(v))) for v in values]
    allowed = re.compile(ALLOWED_EMAIL + ('|' + a.allow_email if a.allow_email else ''))
    found = list(scan_tree(a.path, rules, allowed))
    if a.history:
        found += scan_history(a.path, rules, allowed)
    if a.dist:
        found += scan_dist(a.path, a.max_mb)
    for where, line, name in found:
        print('%s%s: %s' % (where, ':%d' % line if line else '', name))
    print('%d para revisar' % len(found) if found else 'sin hallazgos')
    return bool(found)


if __name__ == '__main__':
    sys.exit(main())
