import os
import subprocess
import sys
import tempfile
import unittest

from common import SCRIPTS, load, numpy as np


@unittest.skipUnless(np, 'necesita NumPy')
class FieldCodec(unittest.TestCase):
    def setUp(self):
        self.codec = load('field_codec')

    def test_round_trip(self):
        lon, lat, u, v = self.codec.example()
        head, out = self.codec.decode(self.codec.encode('cur', '2026-01-01', lon, lat, [('u', u, 'lin', (-1, 1)), ('v', v, 'lin', None)]))
        self.assertEqual((head['nx'], head['ny']), (lon.size, lat.size))
        self.assertLess(np.nanmax(np.abs(out['u'] - np.clip(u, -1, 1)[::-1])), 2 / 254)
        self.assertTrue(np.array_equal(np.isnan(out['v']), np.isnan(v[::-1])))

    def test_north_is_first_row(self):
        z = np.array([[1., 1.], [2., 2.], [3., 3.]])
        for lat, data in (([-50, -49, -48], z), ([-48, -49, -50], z[::-1])):
            head, out = self.codec.decode(self.codec.encode('x', 'd', [0, 1], lat, [('z', data, 'lin', None)]))
            self.assertEqual(head['lat0'], -48)
            self.assertLess(head['dlat'], 0)
            self.assertAlmostEqual(out['z'][0, 0], 3)

    def test_log_and_empty(self):
        z = np.array([[.01, 1.], [10., np.nan]])
        out = self.codec.decode(self.codec.encode('chl', 'd', [0, 1], [1, 0], [('c', z, 'log10', (.01, 10)), ('e', z * np.nan, 'lin', None)]))[1]
        self.assertTrue(np.allclose(out['c'][0], z[0], rtol=.03))
        self.assertTrue(np.isnan(out['e']).all())

    def test_rejects_irregular_grid(self):
        with self.assertRaises(ValueError):
            self.codec.encode('x', 'd', [0, 1, 3], [0, 1], [('z', np.zeros((2, 3)), 'lin', None)])

    def test_same_content_same_name(self):
        lon, lat, u, _ = self.codec.example()
        with tempfile.TemporaryDirectory() as d:
            names = {self.codec.store(d, '20260101', 'cur', self.codec.encode('cur', 'd', lon, lat, [('u', u, 'lin', None)])) for _ in range(2)}
            self.assertEqual(len(names), 1)
            path = os.path.join(d, names.pop()[0])
            out = subprocess.check_output([sys.executable, os.path.join(SCRIPTS, 'field_codec.py'), 'info', path]).decode()
            self.assertIn('con dato', out)


if __name__ == '__main__':
    unittest.main()
