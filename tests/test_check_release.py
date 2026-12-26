import contextlib
import io
import os
import subprocess
import tempfile
import unittest

from common import ROOT, load

check = load('check_release')
# se arman por partes para que este archivo no parezca una filtración
SECRET = 'gh' + 'p_' + 'A1b2C3d4' * 5
KEY = '-----BEGIN OPENSSH PRIVATE ' + 'KEY-----'


class CheckRelease(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = os.path.join(self.tmp.name, 'web')
        os.makedirs(self.dir)

    def tearDown(self):
        self.tmp.cleanup()

    def put(self, name, text):
        path = os.path.join(self.dir, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, 'w', encoding='utf-8') as h:
            h.write(text)

    def run_check(self, *args):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = check.main([self.dir, *args])
        return int(bool(code)), out.getvalue()

    def test_finds_without_showing(self):
        self.put('a.js', 'const t = "%s"' % SECRET)
        self.put('b.txt', KEY)
        self.put('c.py', 'pass' + 'word = "abcdefgh1"')
        self.put('d.md', 'https://ana:' + 'clave123' + '@sitio.org/x')
        self.put('e.md', 'escribe a ana.perez@' + 'instituto.edu')
        code, out = self.run_check()
        self.assertEqual(code, 1)
        for name in ('a.js:1', 'b.txt:1', 'c.py:1', 'd.md:1', 'e.md:1'):
            self.assertIn(name, out)
        for text in (SECRET, 'abcdefgh1', 'clave123', 'ana.perez'):
            self.assertNotIn(text, out)

    def test_innocent_text(self):
        self.put('a.ts', 'const password = form.password; // pass: string\nheaders = {Authorization: `Bearer ${key}`}')
        self.put('b.sh', 'git config user.email 123+ana@users.noreply.github.com; git clone git@github.com:ana/web.git')
        self.assertEqual(self.run_check()[0], 0)

    def test_credential_files_and_public_env(self):
        self.put('.env.production', 'VITE_API=https://buzon.example.workers.dev\n')
        self.assertEqual(self.run_check()[0], 0)
        self.put('.env.production', 'VITE_API=x\nTOKEN=y\n')
        self.assertIn('.env.production:2', self.run_check()[1])
        self.put('red.ovpn', 'x')
        self.assertIn('red.ovpn', self.run_check()[1])

    def test_reserved_words_stay_secret(self):
        words = os.path.join(self.tmp.name, 'reservadas.txt')
        with open(words, 'w') as h:
            h.write('# servidor\nneptuno-interno\n')
        self.put('a.md', 'corre en Neptuno-Interno')
        code, out = self.run_check('--deny', words)
        self.assertEqual(code, 1)
        self.assertNotIn('neptuno', out.lower())
        self.put('lista.txt', 'x')
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            check.main([self.dir, '--deny', os.path.join(self.dir, 'lista.txt')])

    def test_exact_secret(self):
        value = os.path.join(self.tmp.name, 'clave')
        with open(value, 'w') as h:
            h.write('zorro-azul-mar-quieto\n')
        self.put('a.js', 'x="zorro-azul-mar-quieto"')
        self.assertEqual(self.run_check()[0], 0)
        code, out = self.run_check('--secret', value)
        self.assertEqual(code, 1)
        self.assertNotIn('zorro', out)

    def test_random_key_and_home(self):
        self.put('a.py', 'SERVER_' + 'KEY = "' + '0123456789abcdef' * 3 + '"')
        self.put('b.md', 'cd /ho' + 'me/ana')
        out = self.run_check()[1]
        self.assertIn('a.py:1', out)
        self.assertIn('b.md:1', out)

    def test_not_an_email_nor_a_password(self):
        self.put('a.html', '<img src="icono@2x.png">')
        self.put('b.ts', '{password: "Contraseña", token: "Clave del pedido"}')
        self.put('c.txt', 'Committer: GitHub <noreply@github.com>')
        self.assertEqual(self.run_check()[0], 0, self.run_check()[1])

    def test_dist(self):
        self.put('index.html', '<meta http-equiv="Content-Security-Policy" content="default-src \'self\'"><link rel="canonical" href="https://x.org/"><script src="./a.js"></script>')
        self.put('a.js', '1')
        self.assertEqual(self.run_check('--dist')[0], 0)
        self.put('index.html', '<script src=https://cdn.example.org/x.js></script>')
        self.put('datos.sqlite', 'x')
        out = self.run_check('--dist')[1]
        for text in ('otro dominio', 'sin política', 'datos.sqlite'):
            self.assertIn(text, out)

    def test_history(self):
        git = lambda *a: subprocess.check_call(['git', '-C', self.dir, '-c', 'user.name=Ana', '-c', 'user.email=1+ana@users.noreply.github.com', *a], stdout=subprocess.DEVNULL)
        git('init', '-q')
        self.put('a.js', SECRET)
        git('add', '-A')
        git('commit', '-qm', 'uno')
        self.put('a.js', 'nada')
        git('commit', '-qam', 'dos')
        self.assertEqual(self.run_check()[0], 0)
        code, out = self.run_check('--history')
        self.assertEqual(code, 1)
        self.assertNotIn(SECRET, out)

    def test_this_repository_is_clean(self):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = check.main([ROOT])
        self.assertFalse(code, out.getvalue())


if __name__ == '__main__':
    unittest.main()
