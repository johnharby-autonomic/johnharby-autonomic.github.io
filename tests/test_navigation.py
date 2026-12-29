"""Shared dropdown regressions. Session designation: Not a Contribution."""
from pathlib import Path
import re
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class NavigationTests(unittest.TestCase):
    def test_autonomous_systems_in_every_existing_dropdown(self):
        checked = 0
        for path in sorted(ROOT.glob('*.html')):
            source = path.read_text()
            menus = re.findall(r'<div class="nav-dd-menu">.*?</div>', source, re.S)
            if not menus:
                continue  # Standalone reports, demo, and launch artwork have no site menu.
            checked += 1
            with self.subTest(page=path.name):
                self.assertEqual(len(menus), 1)
                links = [a for t, a in Page(menus[0]).elements if t == 'a']
                targets = [a.get('href') for a in links]
                self.assertEqual(targets.count('autonomous-systems.html'), 1)
                self.assertIn('>Autonomous Systems</a>', menus[0])
                for target in ('assuredprocess.html', 'assured.html', 'assuredcode-c.html', 'assured-test.html'):
                    self.assertEqual(targets.count(target), 1)
                for target in targets:
                    self.assertTrue((ROOT / target).is_file(), target)
                current = [a.get('href') for a in links if a.get('aria-current') == 'page']
                if path.name == 'autonomous-systems.html':
                    self.assertEqual(current, ['autonomous-systems.html'])
                else:
                    self.assertNotIn('autonomous-systems.html', current)
        self.assertEqual(checked, 19)


if __name__ == '__main__':
    unittest.main()
