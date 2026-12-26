import glob
import os
import re
import unittest

from common import ROOT, SKILL

DOCS = [f for f in glob.glob(ROOT + '/**/*.md', recursive=True) if '/templates/' not in f]


def read(f):
    with open(f, encoding='utf-8') as h:
        return h.read()


class Docs(unittest.TestCase):
    def test_local_links(self):
        for f in DOCS:
            text = read(f)
            anchors = set(re.findall(r'<a id="([^"]+)"', text))
            for link in re.findall(r'(?:\]\(|src=")(?!https?://)([^)"\s]+)', text):
                path, _, anchor = link.partition('#')
                if path:
                    self.assertTrue(os.path.exists(os.path.join(os.path.dirname(f), path)), '%s -> %s' % (os.path.relpath(f, ROOT), link))
                else:
                    self.assertIn(anchor, anchors, os.path.relpath(f, ROOT))

    def test_every_reference_is_reachable(self):
        main = read(SKILL + '/SKILL.md')
        for f in glob.glob(SKILL + '/references/*.md'):
            self.assertIn('references/' + os.path.basename(f), main)
        for f in glob.glob(SKILL + '/scripts/*.py'):
            self.assertIn('scripts/' + os.path.basename(f), main)

    def test_quoted_package_files_exist(self):
        for f in DOCS:
            for path in re.findall(r'`((?:assets/templates|scripts)/[^`\s]+)', read(f)):
                self.assertTrue(os.path.exists(os.path.join(SKILL, path)), '%s -> %s' % (os.path.relpath(f, ROOT), path))

    def test_metadata(self):
        head = re.match(r'---\nname: (\S+)\ndescription: (.+)\n---\n', read(SKILL + '/SKILL.md'))
        self.assertTrue(head)
        self.assertEqual(head.group(1), os.path.basename(SKILL))
        self.assertLessEqual(len(head.group(2)), 1024)
        self.assertNotRegex(head.group(2), r': |[<>]')
        self.assertLess(len(read(SKILL + '/SKILL.md').splitlines()), 200)

    def test_readme_has_both_languages(self):
        spanish, english = read(ROOT + '/README.md').split('<a id="english"></a>')
        links = lambda t: set(re.findall(r'\]\(([^)#]+)', t))
        self.assertEqual(links(spanish) - links(english) - {'docs/method.md'}, set())
        self.assertEqual(len(re.findall(r'^## ', spanish, re.M)), len(re.findall(r'^## ', english, re.M)))


if __name__ == '__main__':
    unittest.main()
