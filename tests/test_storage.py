"""El almacén de las plantillas: capas con atraso, versión de más detalle, nombres y corridas de pronóstico, sin red."""
import contextlib
import datetime as D
import glob
import io
import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

from common import load, numpy

scaffold = load('scaffold')
ARGS = ['--name', 'Prueba', '--slug', 'prueba', '--region', '-68', '-35', '-60', '-28']


@unittest.skipUnless(numpy, 'necesita NumPy')
class Storage(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.tmp.cleanup()

    def project(self, *extra):
        dest = os.path.join(self.tmp.name, 'p%d' % len(os.listdir(self.tmp.name)))
        with contextlib.redirect_stdout(io.StringIO()):
            scaffold.main([*ARGS, *extra, dest])
        return dest

    def python(self, dest, code):
        r = subprocess.run([sys.executable, '-c', textwrap.dedent(code)], cwd=dest + '/pipeline', stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           env=dict(os.environ, PYTHONPATH='.', PYTHONDONTWRITEBYTECODE='1'))
        self.assertEqual(r.returncode, 0, r.stdout.decode())
        return json.loads(r.stdout.decode().splitlines()[-1])

    COMMON = '''
        import json, os, datetime as D, numpy as np, almacen as a, codec
        hoy = D.datetime.now(D.timezone.utc).date()
        dia = lambda k: (hoy + D.timedelta(days=k)).isoformat()
        lon, lat, u, v = codec.example('2026-01-05', *a.REGION)
        def poner(capa, clave, **k): a.agregar(capa, clave, lon, lat, [('z', u, 'lin', None)], **k)
    '''

    def test_window_follows_main_layer(self):
        m = self.python(self.project(), self.COMMON + '''
        [poner('cur', dia(-k)) for k in range(1, 17)]
        [poner('pron', dia(k)) for k in range(-1, 11)]
        poner('sss', dia(-25))
        m = a.manifiesto(); print(json.dumps(dict(dias=m['days'], pron=len(m['layers']['pron']), sss=len(m['layers']['sss']), ayer=dia(-1))))''')
        self.assertEqual((len(m['dias']), m['dias'][-1], m['pron'], m['sss']), (15, m['ayer'], 12, 1))

    def test_stalled_main_layer_does_not_hide_others(self):
        m = self.python(self.project(), self.COMMON + '''
        poner('cur', dia(-9)); poner('sst', dia(-1))
        m = a.manifiesto(); print(json.dumps(dict(dias=m['days'], ayer=dia(-1))))''')
        self.assertEqual(m['dias'][-1], m['ayer'])

    def test_detailed_version_survives_pruning(self):
        m = self.python(self.project(), self.COMMON + '''
        poner('sst', dia(-1), hd=(lon, lat, [('z', v, 'lin', None)]))
        a.podar(30); mal = a.revisar(); r = a.manifiesto()['layers']['sst'][dia(-1)]
        antes = [os.path.exists(a.DATA + '/' + x['f']) for x in a.versiones(r)]
        open(a.DATA + '/' + r['hd']['f'], 'w').close(); print(json.dumps(dict(antes=antes, mal=mal, despues=a.revisar())))''')
        self.assertEqual((m['antes'], m['mal'], len(m['despues'])), ([True, True], [], 1))

    def test_bad_layer_name_fails_alone(self):
        m = self.python(self.project(), self.COMMON + '''
        try: poner('chl_7d', dia(-1)); e = ''
        except ValueError as x: e = str(x)
        print(json.dumps(e))''')
        self.assertIn('chl_7d', m)

    def test_manual_notice_ignored_with_a_trace(self):
        dest = self.project()
        with open(dest + '/avisos.json', 'w') as h:
            h.write('[{"text": {"es": "hola"}}, {"text": {"es": "a", "en": "b"}}]')
        self.assertEqual(len(self.python(dest, self.COMMON + '    print(json.dumps(a.manuales()))')), 1)

    # una fuente falsa con la misma forma que gfs.corrida: u = paso, v = 0, ráfaga menor que el viento
    FAKE = '''
        import gfs, fuentes
        inicio = D.datetime.now(D.timezone.utc).replace(minute=0, second=0, microsecond=0) - D.timedelta(hours=5)
        def corrida(i, pasos, region):
            for p in pasos:
                if p == getattr(gfs, 'corte', None): raise OSError('sin red')
                yield p, (lon, lat, dict(u=u * 0 + p / 2, v=u * 0, gust=u * 0 + 1, pmsl=u * 0 + 101300 + p))
        gfs.ultima, gfs.corrida = (lambda paso: gfs.inicio), corrida
        gfs.inicio = inicio
    '''

    def test_forecast_single_file(self):
        m = self.python(self.project('--forecast'), self.COMMON + self.FAKE + '''
        fuentes.bajar('gfs', 15); m = a.manifiesto(fuentes.PASOS); r = m['layers']['gust'][m['days'][-1]]
        h, z = codec.decode(open(a.DATA + '/' + r['f'], 'rb').read())
        viento = codec.decode(open(a.DATA + '/' + m['layers']['wind'][m['days'][-1]]['f'], 'rb').read())[1]
        gfs.inicio += D.timedelta(hours=6); gfs.corte = 30
        try: fuentes.bajar('gfs', 15)
        except OSError: pass
        print(json.dumps(dict(dias=m['days'], bandas=len(h['bands']), rafaga=float(np.nanmax(z['gust+060'])), cero=float(np.nanmax(np.abs(viento['v+060']))),
                              despues=a.manifiesto(fuentes.PASOS)['days'], edad=a.horas(m['days'][-1]))))''')
        self.assertEqual((len(m['dias']), m['bandas'], m['cero'], m['despues']), (1, 21, 0, m['dias']))
        self.assertAlmostEqual(m['rafaga'], 30, delta=.3)
        self.assertTrue(5 <= m['edad'] < 6.1)

    def test_forecast_one_file_per_step(self):
        dest = self.project('--forecast')
        path = dest + '/pipeline/fuentes.py'
        with open(path, encoding='utf-8') as h:
            text = h.read()
        with open(path, 'w', encoding='utf-8') as h:
            h.write(text.replace('JUNTOS = True', 'JUNTOS = False'))
        m = self.python(dest, self.COMMON + self.FAKE + '''
        cuantas = lambda: sorted({d[:13] for d in a.manifiesto(fuentes.PASOS)['days']})
        fuentes.bajar('gfs', 15); una = cuantas()
        gfs.inicio += D.timedelta(hours=1); gfs.corte = 30
        try: fuentes.bajar('gfs', 15)
        except OSError: pass
        media = cuantas(); gfs.corte = None; fuentes.bajar('gfs', 15); dos = cuantas()
        gfs.inicio += D.timedelta(hours=1); fuentes.bajar('gfs', 15); tres = cuantas()
        a.podar(0 if dia(0) > gfs.inicio.date().isoformat() else 30)
        print(json.dumps(dict(una=una, media=media, dos=len(dos), tres=len(tres), archivos=len(a.manifiesto(fuentes.PASOS)['layers']['gust']))))''')
        self.assertEqual((m['media'], m['dos'], m['tres']), (m['una'], 2, 2))
        self.assertEqual(m['archivos'], 42)
        names = [os.path.basename(f) for f in glob.glob(dest + '/almacen/data/2*/gust*')]
        self.assertRegex(names[0], r'^gust-\d\d-\d{3}\.[0-9a-f]{10}\.bin$')

    def test_crop_across_greenwich(self):
        m = self.python(self.project('--forecast'), '''
        import json, numpy as np, gfs
        lon, lat = np.arange(0, 360, .25), np.arange(90, -90.1, -.25)
        x, y, z = gfs.recortar(lon, lat, np.repeat(lon[None], lat.size, 0), [-2, 40, 3, 45])
        print(json.dumps([x[0], x[-1], len(x), bool((np.diff(x) > 0).all()), z[0, 0], z[0, -1]]))''')
        self.assertEqual(m, [-2, 3, 21, True, 358, 3])


if __name__ == '__main__':
    unittest.main()
