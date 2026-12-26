"""Ensayo completo en una carpeta temporal: crear, calcular, publicar en un repositorio local, comprobar desde afuera y romper cosas."""
import contextlib
import functools
import glob
import http.server
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest

from common import SKILL, load, numpy

scaffold, site = load('scaffold'), load('check_site')
ARGS = ['--name', 'Prueba Scope', '--slug', 'prueba-scope', '--owner', 'ana-mar', '--region', '-65', '-45', '-50', '-30']


def quiet(fn, *a):
    with contextlib.redirect_stdout(io.StringIO()) as out, contextlib.redirect_stderr(io.StringIO()):
        code = fn(*a)
    return bool(code), out.getvalue()


class Skeleton(unittest.TestCase):
    def test_files_are_complete(self):
        with tempfile.TemporaryDirectory() as d:
            for n, extra in enumerate(([], ['--forecast', '--zone', 'America/Argentina/Cordoba'], ['--requests'])):
                dest = os.path.join(d, 'x%d' % n)
                quiet(scaffold.main, [*ARGS, *extra, dest])
                files = [f for f in glob.glob(dest + '/**/*', recursive=True) + glob.glob(dest + '/.*') + glob.glob(dest + '/.github/**/*', recursive=True) if os.path.isfile(f)]
                for f in files:
                    with open(f, encoding='utf-8') as h:
                        self.assertFalse(re.search(r'\{\{[A-Z_]+\}\}', h.read()), f)
                self.assertEqual(os.path.exists(dest + '/reglas.json'), '--requests' in extra)
                self.assertEqual(os.path.exists(dest + '/pipeline/gfs.py'), '--forecast' in extra)
                self.assertTrue(os.path.exists(dest + '/.gitignore') and os.path.exists(dest + '/.github/workflows/frescura.yml'))
                self.assertTrue(os.access(dest + '/pipeline/publicar.sh', os.X_OK))
            with open(dest + '/reglas.json') as h:
                self.assertEqual(json.load(h)['region'], [-65, -45, -50, -30])

    def test_rejects_bad_input(self):
        with tempfile.TemporaryDirectory() as d:
            open(os.path.join(d, 'algo'), 'w').close()
            for bad in ([*ARGS, d], [*ARGS[:3], 'Con Espacios', *ARGS[4:], d + '/y'], [*ARGS[:7], '-50', '-45', '-65', '-30', d + '/z']):
                with self.assertRaises(SystemExit):
                    quiet(scaffold.main, bad)
            self.assertEqual(os.listdir(d), ['algo'])

    def test_skill_links_exist(self):
        for f in glob.glob(SKILL + '/**/*.md', recursive=True):
            if '/templates/' in f:
                continue
            with open(f, encoding='utf-8') as h:
                for link in re.findall(r'\]\((?!https?://|#)([^)#\s]+)', h.read()):
                    self.assertTrue(os.path.exists(os.path.join(os.path.dirname(f), link)), '%s -> %s' % (os.path.basename(f), link))


@unittest.skipUnless(numpy and shutil.which('git') and shutil.which('flock') and shutil.which('curl'), 'necesita NumPy, git, flock y curl')
class Rehearsal(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        t = self.tmp.name
        self.dir, repo, public = t + '/p', t + '/remoto.git', t + '/publico'
        quiet(scaffold.main, [*ARGS, self.dir])
        os.makedirs(self.dir + '/app')
        with open(self.dir + '/app/index.html', 'w') as h:
            h.write('<!doctype html><meta http-equiv="Content-Security-Policy" content="default-src \'self\'"><title>Prueba</title>')
        # el repositorio local entrega lo recibido a una carpeta que se sirve por HTTP, como GitHub Pages
        os.makedirs(public)
        subprocess.check_call(['git', 'init', '-q', '--bare', repo])
        with open(repo + '/hooks/post-receive', 'w') as h:
            h.write('#!/bin/sh\ngit --work-tree=%s checkout -f gh-pages\n' % public)
        os.chmod(repo + '/hooks/post-receive', 0o755)

        class Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a):
                pass
        self.server = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Quiet, directory=public))
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.web = 'http://127.0.0.1:%d' % self.server.server_port
        self.env = dict(os.environ, REPO=repo, WEB=self.web, PY=sys.executable, ESPERAS='1', RESERVADAS=t + '/no-hay', PYTHONDONTWRITEBYTECODE='1')
        self.env.pop('ALMACEN', None)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def daily(self, *a):
        code = subprocess.call(['bash', self.dir + '/pipeline/diario.sh', *a], env=self.env)
        logs = sorted(glob.glob(self.dir + '/registro/*.log'), key=os.path.getmtime)
        with open(logs[-1], encoding='utf-8') as h:
            return code, h.read()

    def test_full_path(self):
        code, log = self.daily()
        self.assertEqual(code, 0, log)
        self.assertIn('en línea', log)
        self.assertEqual(quiet(site.main, [self.web, '--all', '--build', self.dir + '/app'])[0], False)
        self.assertEqual(len(glob.glob(self.dir + '/almacen/data/2*/*.bin')), 15)

        with self.subTest('repetir no recalcula'):
            code, log = self.daily()
            self.assertEqual((code, 'listo' in log), (0, False), log)

        with self.subTest('un apagón daña el índice y un campo'):
            damaged = sorted(glob.glob(self.dir + '/almacen/data/2*/*.bin'))[-1]
            open(damaged, 'w').close()
            open(self.dir + '/almacen/indice.json', 'w').close()
            code, log = self.daily()
            self.assertEqual(code, 0, log)
            self.assertIn('dañados, se rehacen: cur', log)
            self.assertGreater(os.path.getsize(damaged), 100)

        with self.subTest('la fuente cae: aviso y se publica igual'):
            path = self.dir + '/pipeline/fuentes.py'
            with open(path, encoding='utf-8') as h:
                code_ok = h.read()
            with open(path, 'w', encoding='utf-8') as h:
                h.write(code_ok.replace("    ultimo = ", "    raise RuntimeError('servidor caído')\n    ultimo = ").replace('aviso=96', 'aviso=1'))
            code, log = self.daily()
            self.assertEqual(code, 1)
            self.assertIn('con fallas en ejemplo', log)
            self.assertIn('en línea', log)
            with open(self.dir + '/publicacion/data/manifest.json', encoding='utf-8') as h:
                self.assertEqual(json.load(h)['notices'][0]['code'], 'download')
            failed, out = quiet(site.main, [self.web])
            self.assertTrue(failed, 'el control externo tiene que fallar: ' + out)
            with open(path, 'w', encoding='utf-8') as h:
                h.write(code_ok)

        with self.subTest('una clave en la app frena la publicación'):
            with open(self.dir + '/app/a.js', 'w') as h:
                h.write('"gh' + 'p_' + 'A1b2C3d4' * 5 + '"')
            code, log = self.daily()
            self.assertEqual(code, 1)
            self.assertIn('No se publica', log)
            self.assertFalse(os.path.exists(self.dir + '/publicacion/a.js'))
            os.remove(self.dir + '/app/a.js')

        with self.subTest('datos viejos publicados recién no pasan por frescos'):
            self.assertTrue(quiet(site.main, [self.web, '--max-data-age-hours', '20'])[0])

        with self.subTest('siempre un solo commit'):
            n = subprocess.check_output(['git', '-C', self.env['REPO'], 'rev-list', '--count', 'gh-pages']).decode().strip()
            self.assertEqual(n, '1')

        with self.subTest('ponerse al día no hace nada si se publicó hace poco'):
            before = len(glob.glob(self.dir + '/registro/*.log'))
            self.assertEqual(subprocess.call(['bash', self.dir + '/pipeline/diario.sh', '--ponerse-al-dia'], env=self.env), 0)
            self.assertEqual(len(glob.glob(self.dir + '/registro/*.log')), before)


if __name__ == '__main__':
    unittest.main()
