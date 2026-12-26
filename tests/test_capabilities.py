"""Regression checks for the static capability statement (standard library only)."""
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import unittest
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, source):
        super().__init__(convert_charrefs=True)
        self.elements = []
        self.feed(source)

    def handle_starttag(self, tag, attrs):
        self.elements.append((tag, dict(attrs)))


class CapabilitiesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'capabilities.html').read_text()
        cls.page = Page(cls.source)

    def test_main_landmark_and_single_title(self):
        tags = Counter(tag for tag, _ in self.page.elements)
        self.assertEqual(tags['main'], 1)
        self.assertEqual(tags['h1'], 1)
        self.assertEqual(tags['article'], 6)

    def test_unique_ids(self):
        ids = [attrs['id'] for _, attrs in self.page.elements if 'id' in attrs]
        self.assertEqual(len(ids), len(set(ids)))

    def test_local_links_and_fragments_exist(self):
        ids = {attrs['id'] for _, attrs in self.page.elements if 'id' in attrs}
        for tag, attrs in self.page.elements:
            value = attrs.get('href') or attrs.get('src')
            if not value:
                continue
            link = urlsplit(value)
            if link.scheme or link.netloc:
                continue
            with self.subTest(link=value):
                if link.path:
                    self.assertTrue((ROOT / link.path).is_file())
                elif link.fragment:
                    self.assertIn(link.fragment, ids)

    def test_section_labels_resolve(self):
        ids = {attrs['id'] for _, attrs in self.page.elements if 'id' in attrs}
        for tag, attrs in self.page.elements:
            if tag in ('section', 'aside'):
                self.assertIn(attrs.get('aria-labelledby'), ids)

    def test_contact_and_company_details_preserved(self):
        for value in ('YAYREBPA5DP8', '202Z5', 'Temecula, California',
                      'mailto:jharby@functormodel.ai', 'tel:+19517402650'):
            self.assertIn(value, self.source)

    def test_stylesheet_and_responsive_layout(self):
        self.assertIn(('link', {'rel': 'stylesheet', 'href': 'styles.css'}), self.page.elements)
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.capabilities-page .cards', css)
        self.assertIn('@media (max-width:760px)', css)
        self.assertIn('grid-template-columns:minmax(0,1fr)', css)


if __name__ == '__main__':
    unittest.main()
