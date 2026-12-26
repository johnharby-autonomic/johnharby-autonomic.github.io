"""Checks for the AssuredProcess lifecycle page and renamed diagrams."""
from pathlib import Path
from urllib.parse import urlsplit
import struct
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class AssuredProcessTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'assuredprocess.html').read_text()
        cls.page = Page(cls.source)

    def test_complete_document_and_landmarks(self):
        self.assertTrue(self.source.startswith('<!DOCTYPE html>'))
        tags = [t for t, _ in self.page.elements]
        for tag in ('html', 'head', 'body', 'main', 'h1', 'title'):
            self.assertEqual(tags.count(tag), 1, tag)
        self.assertTrue(self.source.rstrip().endswith('</html>'))
        self.assertIn(('meta', {'name': 'viewport', 'content': 'width=device-width, initial-scale=1'}), self.page.elements)

    def test_labels_and_unique_ids(self):
        ids = [a['id'] for _, a in self.page.elements if 'id' in a]
        self.assertEqual(len(ids), len(set(ids)))
        for tag, attrs in self.page.elements:
            if tag == 'section':
                self.assertIn(attrs.get('aria-labelledby'), ids)

    def test_local_links_and_cross_page_fragments(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                link = urlsplit(attrs.get(key, ''))
                if link.scheme or link.netloc:
                    continue
                with self.subTest(url=link.geturl()):
                    target = ROOT / (link.path or 'assuredprocess.html')
                    self.assertTrue(target.is_file())
                    if link.fragment:
                        ids = {a['id'] for _, a in Page(target.read_text()).elements if 'id' in a}
                        self.assertIn(link.fragment, ids)

    def test_pngs_and_intrinsic_dimensions(self):
        images = [a for t, a in self.page.elements if t == 'img']
        self.assertEqual({a['src'] for a in images}, {
            'images/assuredprocess-certify.png', 'images/assuredprocess-deploy.png'})
        for attrs in images:
            data = (ROOT / attrs['src']).read_bytes()
            self.assertEqual(data[:8], b'\x89PNG\r\n\x1a\n')
            self.assertEqual(struct.unpack('>II', data[16:24]), (int(attrs['width']), int(attrs['height'])))
            self.assertTrue(attrs.get('alt'))
        self.assertNotIn('.avif', self.source)
        self.assertNotIn('file://', self.source)
        self.assertNotIn('images/archive/', self.source)

    def test_blue_green_explanation_matches_replacement(self):
        for text in ('outputs are captured but not actuated', 'green becomes authoritative',
                     'blue remains authoritative', 'failure is queued'):
            self.assertIn(text, self.source)

    def test_three_assurance_stages_and_repair(self):
        for text in ('01 / Design time', '02 / Generation time', '03 / Deployment time',
                     'Repair the candidate. Repeat the evidence.',
                     'not an independent regulatory certification'):
            self.assertIn(text, self.source)
        self.assertNotIn('Figure 3 -', self.source)
        self.assertNotIn('Figure 4 -', self.source)

    def test_navigation_and_new_tabs(self):
        current = [a for _, a in self.page.elements if a.get('aria-current') == 'page']
        self.assertEqual(len(current), 1)
        self.assertEqual(current[0]['href'], 'assuredprocess.html')
        toggle = next(a for t, a in self.page.elements if t == 'button' and a.get('class') == 'nav-toggle')
        self.assertIn('onclick', toggle)
        for tag, attrs in self.page.elements:
            if tag == 'a' and attrs.get('target') == '_blank':
                self.assertIn('noopener', attrs.get('rel', '').split())

    def test_mobile_image_styles(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.process-page .process-stages,.process-page .process-detail-grid,.process-page .process-repair,.process-page .cards{grid-template-columns:minmax(0,1fr)}', css)
        self.assertIn('.process-page .process-pipeline img{display:block;width:100%;height:auto;', css)


if __name__ == '__main__':
    unittest.main()
