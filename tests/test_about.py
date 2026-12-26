"""Regression checks for the company and founder narrative."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]


class Text(HTMLParser):
    def __init__(self, source):
        super().__init__()
        self.parts = []
        self.feed(source)

    def handle_data(self, data):
        self.parts.append(data)


class AboutTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'about.html').read_text()
        cls.page = Page(cls.source)
        cls.main = cls.source.split('<main', 1)[1].split('</main>', 1)[0]

    def test_main_structure_and_labels(self):
        tags = [t for t, _ in self.page.elements]
        self.assertEqual(tags.count('main'), 1)
        self.assertEqual(tags.count('h1'), 1)
        ids = [a['id'] for _, a in self.page.elements if 'id' in a]
        self.assertEqual(len(ids), len(set(ids)))
        for tag, attrs in self.page.elements:
            if tag == 'section':
                self.assertIn(attrs.get('aria-labelledby'), ids)

    def test_focused_length(self):
        words = ' '.join(Text('<main' + self.main).parts).split()
        self.assertGreaterEqual(len(words), 500)
        self.assertLessEqual(len(words), 700)

    def test_company_and_founder_story_preserved(self):
        for value in ('AssuredCode-C', 'AssuredProcess', 'John M. Harby', 'pure mathematics',
                      'HP e-speak', 'Intuit', 'BEA Systems', 'IBM Global Services',
                      'SOA Blueprints', 'OASIS SOA Reference Model', 'JAX-RS', 'JMS 2.0'):
            self.assertIn(value, self.main)

    def test_removed_fragments_and_associates_list(self):
        for value in ('Covid vaccine', '78%', '80%', 'Harby, s', 'Google Scholar</p>',
                      'LinkedIn</p>', 'ORCID</p>', 'Ken Ribet', 'Martin Fowler', 'Walter Gilbert'):
            self.assertNotIn(value, self.main)
        self.assertIn('teachers and colleagues', self.main)

    def test_local_destinations_exist(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                link = urlsplit(attrs.get(key, ''))
                if link.scheme or link.netloc:
                    continue
                if link.path:
                    self.assertTrue((ROOT / link.path).is_file(), link.path)

    def test_navigation_is_not_duplicated(self):
        header = self.source.split('<header', 1)[1].split('</header>', 1)[0]
        links = [a.get('href') for t, a in Page('<header' + header).elements if t == 'a']
        self.assertEqual(links.count('assuredcode-c.html'), 1)
        self.assertEqual(links.count('assuredprocess.html'), 1)
        current = [a for _, a in self.page.elements if a.get('aria-current') == 'page']
        self.assertEqual([a['href'] for a in current], ['about.html'])

    def test_scoped_reading_and_mobile_styles(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.about-page .about-reading{max-width:848px}', css)
        self.assertIn('.about-page section.block{padding:44px 0}', css)


if __name__ == '__main__':
    unittest.main()
