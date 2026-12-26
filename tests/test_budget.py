import contextlib
import io
import unittest

from common import load

budget = load('budget')


class Budget(unittest.TestCase):
    def run_it(self, *a):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            code = budget.main(list(a))
        return bool(code), out.getvalue()

    def test_numbers(self):
        r = budget.plan(480, {'cur': 37, 'adt': 13}, {'sst': 60}, 15, 30, [128], 100)
        self.assertEqual(r['first'], 530)
        self.assertAlmostEqual(r['wait'][128], 33.125)
        self.assertAlmostEqual(r['site'], (480 + 110 * 15) / 1000)

    def test_limits(self):
        self.assertFalse(self.run_it('--app-kb', '480', '--view', 'cur=37')[0])
        self.assertTrue(self.run_it('--app-kb', '480', '--view', 'cur=60000')[0])

    def test_bad_input(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            budget.main(['--app-kb', '1', '--view', 'cur'])


if __name__ == '__main__':
    unittest.main()
