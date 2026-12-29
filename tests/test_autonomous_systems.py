"""Autonomy-page regressions. Session designation: Not a Contribution."""
from pathlib import Path
from urllib.parse import urlsplit
import struct
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class AutonomousSystemsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'autonomous-systems.html').read_text()
        cls.page = Page(cls.source)
        cls.ids = [a['id'] for _, a in cls.page.elements if 'id' in a]

    def test_document_landmarks_and_labels(self):
        tags = [t for t, _ in self.page.elements]
        for tag in ('html', 'head', 'body', 'main', 'h1', 'title'):
            self.assertEqual(tags.count(tag), 1, tag)
        self.assertEqual(len(self.ids), len(set(self.ids)))
        for tag, attrs in self.page.elements:
            if tag in ('section', 'aside'):
                self.assertIn(attrs.get('aria-labelledby'), self.ids)
        self.assertTrue(self.source.rstrip().endswith('</html>'))

    def test_links_resources_and_fragments(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                link = urlsplit(attrs.get(key, ''))
                if link.scheme or link.netloc:
                    continue
                target = ROOT / (link.path or 'autonomous-systems.html')
                self.assertTrue(target.is_file(), str(target))
                if link.fragment:
                    ids = {a['id'] for _, a in Page(target.read_text()).elements if 'id' in a}
                    self.assertIn(link.fragment, ids)

    def test_original_diagrams_and_dimensions(self):
        images = [a for t, a in self.page.elements if t == 'img']
        self.assertEqual({a['src'] for a in images}, {
            'images/ACC-greenfield.png', 'images/ACC-brownfield.png'})
        for attrs in images:
            data = (ROOT / attrs['src']).read_bytes()
            self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack('>II', data[16:24]),
                             (int(attrs['width']), int(attrs['height'])))
            self.assertGreater(len(attrs['alt']), 80)
            self.assertEqual(attrs['loading'], 'lazy')
        self.assertEqual(self.source.count('<figcaption>'), 2)

    def test_navigation_accessibility_and_new_tabs(self):
        current = [a['href'] for _, a in self.page.elements if a.get('aria-current') == 'page']
        self.assertEqual(current, ['autonomous-systems.html'])
        toggle = next(a for t, a in self.page.elements if a.get('class') == 'nav-toggle')
        self.assertEqual(toggle['aria-expanded'], 'false')
        self.assertIn(toggle['aria-controls'], self.ids)
        self.assertIn("setAttribute('aria-expanded'", toggle['onclick'])
        self.assertIn('Skip to content', self.source)
        for tag, attrs in self.page.elements:
            if tag == 'a' and attrs.get('target') == '_blank':
                self.assertIn('noopener', attrs.get('rel', '').split())

    def test_three_paths_and_both_architectures(self):
        for text in ('01 / Execute', '02 / Reuse', '03 / Generate',
                     '01 / New systems', '02 / Existing systems',
                     'immutable artifact', 'renewed verification and approval'):
            self.assertIn(text, self.source)

    def test_applications_are_qualified_not_endorsements(self):
        for text in ('Robotics', 'Vehicles &amp; mobility', 'Aerospace &amp; space',
                     'Manufacturing', 'Energy &amp; infrastructure', 'Defense support',
                     'not claims of customer deployments', 'not evidence of a deployed autonomous system'):
            self.assertIn(text, self.source)
        for text in ('Elon', 'Tesla', 'SpaceX', 'military-grade', 'system, s', 'controller, s'):
            self.assertNotIn(text, self.source)

    def test_safety_scope_and_timing_are_explicit(self):
        for text in ('outputs captured but not actuated', 'Failed gates leave the candidate inactive',
                     'not an emergency-response guarantee', 'established safe response',
                     'not, by itself, proof of system safety', 'compilation, verification, shadow evaluation'):
            self.assertIn(text, self.source)

    def test_pilot_demo_and_lifecycle_destinations(self):
        links = {a.get('href') for t, a in self.page.elements if t == 'a'}
        self.assertTrue({'console_demo.html', 'assuredprocess.html', 'assuredcode-c.html'} <= links)
        self.assertTrue(any(h and h.startswith('mailto:jharby@functormodel.ai?subject=') for h in links))

    def test_scoped_responsive_layout(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.autonomy-page .autonomy-diagram img{display:block;width:100%;height:auto;', css)
        self.assertIn('.autonomy-page .autonomy-pilot-grid{grid-template-columns:minmax(0,1fr)}', css)
        self.assertIn('.autonomy-page a:focus-visible', css)
        self.assertIn('prefers-reduced-motion:reduce', css)


if __name__ == '__main__':
    unittest.main()
