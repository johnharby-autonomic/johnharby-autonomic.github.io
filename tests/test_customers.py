"""Regression checks for the marketplace referral page."""
from pathlib import Path
from urllib.parse import urlsplit
import unittest
from test_functor import Page

ROOT = Path(__file__).resolve().parents[1]
MARKETPLACE = 'https://aws.amazon.com/marketplace/seller-profile?id=seller-th6la4sf4ltmq'


class CustomersTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = (ROOT / 'customers.html').read_text()
        cls.page = Page(cls.source)

    def test_original_marketplace_destination_preserved(self):
        links = [a for t, a in self.page.elements if t == 'a' and a.get('href') == MARKETPLACE]
        self.assertEqual(len(links), 1)
        self.assertEqual(links[0]['target'], '_blank')
        self.assertIn('noopener', links[0]['rel'].split())
        self.assertIn('(opens in a new tab)', self.source)

    def test_correct_metadata_and_navigation(self):
        self.assertIn('<title>Customers &amp; Purchasing | Autonomic AI, LLC</title>', self.source)
        current = [a for t, a in self.page.elements if a.get('aria-current') == 'page']
        self.assertEqual(len(current), 1)
        self.assertEqual(current[0]['href'], 'customers.html')
        self.assertNotIn('<a href="functor.html" class="active">', self.source)

    def test_structure_and_section_labels(self):
        tags = [t for t, _ in self.page.elements]
        self.assertEqual(tags.count('main'), 1)
        self.assertEqual(tags.count('h1'), 1)
        self.assertNotIn('center', tags)
        ids = [a['id'] for _, a in self.page.elements if 'id' in a]
        self.assertEqual(len(ids), len(set(ids)))
        for _, attrs in self.page.elements:
            if 'aria-labelledby' in attrs:
                self.assertIn(attrs['aria-labelledby'], ids)

    def test_local_links_exist(self):
        for _, attrs in self.page.elements:
            for key in ('href', 'src'):
                link = urlsplit(attrs.get(key, ''))
                if link.path and not link.scheme and not link.netloc:
                    self.assertTrue((ROOT / link.path).is_file(), link.path)

    def test_contact_links(self):
        links = {a.get('href') for t, a in self.page.elements if t == 'a'}
        self.assertTrue({'mailto:jharby@functormodel.ai', 'tel:+19517402650'} <= links)

    def test_mobile_and_keyboard_styles(self):
        css = (ROOT / 'styles.css').read_text()
        self.assertIn('.customers-page .customers-entry,.customers-page .customers-contact-layout{grid-template-columns:minmax(0,1fr)', css)
        self.assertIn('.customers-page a:focus-visible', css)


if __name__ == '__main__':
    unittest.main()
