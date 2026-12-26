"""Regression tests for the Functor Models page; no external dependencies."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import struct
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.elements = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class FunctorTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'functor.html').read_text()
        cls.page = Page(cls.source)
        cls.ids = [a['id'] for _, a in cls.page.elements if 'id' in a]

    def test_landmarks_and_title(self):
        tags = [t for t, _ in self.page.elements]
        self.assertEqual(tags.count('main'), 1)
        self.assertEqual(tags.count('h1'), 1)
        self.assertEqual(len(self.ids), len(set(self.ids)))

    def test_local_resources_and_fragments(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                url = urlsplit(attrs.get(key, ''))
                if url.scheme or url.netloc:
                    continue
                with self.subTest(url=url.geturl()):
                    if url.path:
                        self.assertTrue((ROOT / url.path).is_file())
                    elif url.fragment:
                        self.assertIn(url.fragment, self.ids)

    def test_labels_resolve(self):
        for tag, attrs in self.page.elements:
            if tag == 'section':
                self.assertIn(attrs.get('aria-labelledby'), self.ids)

    def test_original_image_preserved_with_correct_dimensions(self):
        images = [a for t, a in self.page.elements if t == 'img']
        self.assertEqual(len(images), 1)
        img = images[0]
        self.assertEqual(img['src'], 'images/functor-audit.png')
        self.assertTrue(img.get('alt'))
        data = (ROOT / img['src']).read_bytes()
        self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
        self.assertEqual(struct.unpack('>II', data[16:24]),
                         (int(img['width']), int(img['height'])))

    def test_safe_new_tab_links(self):
        for tag, attrs in self.page.elements:
            if tag == 'a' and attrs.get('target') == '_blank':
                self.assertIn('noopener', attrs.get('rel', '').split())

    def test_four_stages_and_evidence_qualification(self):
        self.assertEqual(sum(t == 'li' for t, _ in self.page.elements), 4)
        for text in ('Intent &amp; authorization', 'Peer review &amp; code provenance',
                     'Component versions &amp; event logging', 'Runtime state verification',
                     'not independent attestations', 'A hash alone does not prove'):
            self.assertIn(text, self.source)
        self.assertNotIn('<p>BioGuard</p>', self.source)

    def test_responsive_image_and_layout_rules(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.functor-page .functor-audit-figure img{display:block;width:100%;height:auto;', css)
        self.assertIn('.functor-page .functor-audit-layout{grid-template-columns:minmax(0,1fr)', css)


if __name__ == '__main__':
    unittest.main()
