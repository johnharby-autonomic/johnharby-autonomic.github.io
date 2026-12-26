"""Homepage regression checks using only the Python standard library."""
from pathlib import Path
from urllib.parse import urlsplit
import struct
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class HomeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'index.html').read_text()
        cls.page = Page(cls.source)
        cls.ids = [a['id'] for _, a in cls.page.elements if 'id' in a]

    def test_semantic_structure(self):
        tags = [t for t, _ in self.page.elements]
        self.assertEqual(tags.count('main'), 1)
        self.assertEqual(tags.count('h1'), 1)
        self.assertEqual(len(self.ids), len(set(self.ids)))
        for tag, attrs in self.page.elements:
            if tag == 'section' or 'aria-labelledby' in attrs:
                self.assertIn(attrs.get('aria-labelledby'), self.ids)

    def test_product_led_hero(self):
        hero = self.source.split('<section class="hero home-hero"', 1)[1].split('</section>', 1)[0]
        for text in ('AssuredCode', 'AssuredCode-C', 'href="assured.html"', 'href="assuredcode-c.html"'):
            self.assertIn(text, hero)
        self.assertLess(self.source.index('id="products-title"'), self.source.index('id="foundation-title"'))

    def test_distinct_product_sections(self):
        self.assertIn('id="assuredcode-title"', self.source)
        self.assertIn('id="assuredcodec-title"', self.source)
        self.assertNotIn('AssuredCode / AssuredCode-C</h3>', self.source)

    def test_all_local_targets_and_cross_page_fragments(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                link = urlsplit(attrs.get(key, ''))
                if link.scheme or link.netloc:
                    continue
                with self.subTest(url=link.geturl()):
                    target = ROOT / (link.path or 'index.html')
                    self.assertTrue(target.is_file())
                    if link.fragment:
                        ids = {a['id'] for _, a in Page(target.read_text()).elements if 'id' in a}
                        self.assertIn(link.fragment, ids)

    def test_image_metadata_and_safe_link(self):
        for tag, attrs in self.page.elements:
            if tag == 'img':
                self.assertTrue(attrs.get('alt'))
                data = (ROOT / attrs['src']).read_bytes()
                self.assertEqual(struct.unpack('>II', data[16:24]), (int(attrs['width']), int(attrs['height'])))
            if tag == 'a' and attrs.get('target') == '_blank':
                self.assertIn('noopener', attrs.get('rel', '').split())

    def test_pilot_and_demo_links(self):
        links = {a.get('href') for t, a in self.page.elements if t == 'a'}
        self.assertTrue({'mailto:jharby@functormodel.ai', 'console_demo.html', 'autonomous-systems.html', 'functor.html#logging'} <= links)
        self.assertIn('not a blanket guarantee', self.source)

    def test_scoped_responsive_layout(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.home-page .home-product-grid', css)
        self.assertIn('.home-page .home-demo-layout,.home-page .cards{grid-template-columns:minmax(0,1fr)}', css)


if __name__ == '__main__':
    unittest.main()
