"""Industry-page regressions. Session designation: Not a Contribution."""
from pathlib import Path
from urllib.parse import urlsplit
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class SolutionsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'solutions.html').read_text()
        cls.page = Page(cls.source)
        cls.ids = [a['id'] for _, a in cls.page.elements if 'id' in a]
        cls.main = cls.source.split('<main', 1)[1].split('</main>', 1)[0]

    def test_complete_document_and_landmarks(self):
        self.assertTrue(self.source.startswith('<!DOCTYPE html>'))
        self.assertTrue(self.source.rstrip().endswith('</html>'))
        tags = [t for t, _ in self.page.elements]
        for tag in ('html', 'head', 'body', 'main', 'h1', 'title'):
            self.assertEqual(tags.count(tag), 1, tag)
        self.assertEqual(tags.count('article'), 6)
        self.assertEqual(len(self.ids), len(set(self.ids)))

    def test_section_article_and_aside_labels_resolve(self):
        for tag, attrs in self.page.elements:
            if tag in ('section', 'article', 'aside'):
                self.assertIn(attrs.get('aria-labelledby'), self.ids)

    def test_local_destinations_and_cross_page_fragments(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                link = urlsplit(attrs.get(key, ''))
                if link.scheme or link.netloc:
                    continue
                target = ROOT / (link.path or 'solutions.html')
                with self.subTest(url=link.geturl()):
                    self.assertTrue(target.is_file())
                    if link.fragment:
                        ids = {a['id'] for _, a in Page(target.read_text()).elements if 'id' in a}
                        self.assertIn(link.fragment, ids)

    def test_original_industry_topics_retained(self):
        for text in ('Clinical Graph', 'Clinical research', 'Drug discovery', 'BioGuard',
                     'Cybersecurity &amp; fraud', 'Environmental research', 'biofuel',
                     'Edge AI &amp; robotics', 'Financial services', 'actuarial'):
            self.assertIn(text, self.main)
        for fragment in ('clinical-research', 'drug-discovery', 'cybersecurity', 'environmental', 'edge-ai', 'finance'):
            self.assertIn(fragment, self.ids)

    def test_incomplete_copy_and_unsubstantiated_claims_removed(self):
        for text in ('This demonstration', 'Emergency Hospital Response', 'Six Sigma',
                     '$5 trillion', 'all run on battery power', 'regulatory requirements can be satisfied'):
            self.assertNotIn(text, self.source)
        self.assertIn('not claims of production deployments', self.main)
        self.assertIn('not a diagnostic or treatment system', self.main)
        self.assertIn('independent validation', self.main)
        self.assertIn('not by itself establish regulatory compliance', self.main)
        self.assertIn('not a packaged research platform', self.main)

    def test_problem_to_product_paths_and_pilot(self):
        links = {a.get('href') for t, a in Page('<main' + self.main).elements if t == 'a'}
        self.assertTrue({'assured.html', 'assuredcode-c.html', 'assuredprocess.html',
                         'functor.html', 'functor.html#logging', 'lop.html',
                         'autonomous-systems.html', 'capabilities.html'} <= links)
        self.assertTrue(any(h and h.startswith('mailto:jharby@functormodel.ai?subject=') for h in links))
        self.assertIn('01 / Define', self.main)
        self.assertIn('02 / Integrate', self.main)
        self.assertIn('03 / Evaluate', self.main)
        self.assertIn('non-sensitive summary', self.main)

    def test_skip_link_mobile_toggle_and_existing_dropdown(self):
        self.assertIn('Skip to content', self.source)
        toggle = next(a for t, a in self.page.elements if a.get('class') == 'nav-toggle')
        self.assertEqual(toggle.get('aria-expanded'), 'false')
        self.assertIn(toggle.get('aria-controls'), self.ids)
        self.assertIn("setAttribute('aria-expanded'", toggle['onclick'])
        header = self.source.split('<header', 1)[1].split('</header>', 1)[0]
        self.assertEqual(header.count('href="autonomous-systems.html"'), 1)

    def test_scoped_mobile_and_keyboard_styles(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.solutions-page .solutions-industries{grid-template-columns:repeat(2,minmax(0,1fr))', css)
        self.assertIn('.solutions-page .solutions-contact-grid{grid-template-columns:minmax(0,1fr)}', css)
        self.assertIn('.solutions-page a:focus-visible', css)
        self.assertIn('html:has(.solutions-page){scroll-behavior:auto}', css)
        self.assertNotIn('<style', self.source)


if __name__ == '__main__':
    unittest.main()
