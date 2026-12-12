import unittest
from pathlib import Path

from helpers import REPO
import check_sitemap as cs
import build_site as bs


class SitemapTests(unittest.TestCase):
    def test_every_url_has_a_file(self):
        errs, urls = cs.check(REPO)
        self.assertEqual(errs, [])

    def test_homes_are_present(self):
        errs, urls = cs.check(REPO)
        for l in bs.LANGS:
            self.assertIn(bs.url(bs.path_home(l)), urls)


if __name__ == "__main__":
    unittest.main()
