"""Regression checks for LOP and the user-provided architecture image."""
from pathlib import Path
from urllib.parse import unquote, urlsplit
import struct
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class LOPTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'lop.html').read_text()
        cls.page = Page(cls.source)

    def test_semantic_structure_and_labels(self):
        tags = [t for t, _ in self.page.elements]
        self.assertEqual(tags.count('main'), 1)
        self.assertEqual(tags.count('h1'), 1)
        ids = [a['id'] for _, a in self.page.elements if 'id' in a]
        self.assertEqual(len(ids), len(set(ids)))
        for tag, attrs in self.page.elements:
            if tag == 'section':
                self.assertIn(attrs.get('aria-labelledby'), ids)

    def test_encoded_local_paths_and_fragments(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                value = attrs.get(key, '')
                self.assertNotIn(' ', value)
                link = urlsplit(value)
                if link.scheme or link.netloc:
                    continue
                with self.subTest(url=value):
                    target = ROOT / unquote(link.path or 'lop.html')
                    self.assertTrue(target.is_file())
                    if link.fragment:
                        ids = {a['id'] for _, a in Page(target.read_text()).elements if 'id' in a}
                        self.assertIn(link.fragment, ids)

    def test_replacement_image_dimensions(self):
        images = [a for t, a in self.page.elements if t == 'img']
        self.assertEqual(len(images), 1)
        img = images[0]
        self.assertEqual(img['src'], 'images/LLM%20Offloading.png')
        data = (ROOT / unquote(img['src'])).read_bytes()
        self.assertEqual(struct.unpack('>II', data[16:24]), (int(img['width']), int(img['height'])))
        self.assertTrue(img.get('alt'))
        self.assertNotIn('Dark_LLM_Offloading.png', self.source)
        self.assertNotIn('images/LLM_Offloading.png', self.source)

    def test_roles_and_evaluation_explained(self):
        for text in ('Learning router', 'Data processor', 'Discovery agents &amp; micro models',
                     'LLM &amp; supporting components', 'not mandatory dependencies',
                     'not an automatic efficiency guarantee', 'End-to-end efficiency'):
            self.assertIn(text, self.source)

    def test_navigation_and_new_tab_safety(self):
        current = [a['href'] for _, a in self.page.elements if a.get('aria-current') == 'page']
        self.assertEqual(current, ['lop.html'])
        for tag, attrs in self.page.elements:
            if tag == 'a' and attrs.get('target') == '_blank':
                self.assertIn('noopener', attrs.get('rel', '').split())

    def test_responsive_diagram_and_roles(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.lop-page .lop-diagram img{display:block;width:100%;height:auto;', css)
        self.assertIn('.lop-page .lop-roles > div,.lop-page .cards{grid-template-columns:minmax(0,1fr)}', css)


if __name__ == '__main__':
    unittest.main()
