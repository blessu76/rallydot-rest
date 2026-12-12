import unittest
from pathlib import Path

from helpers import REPO
import kit_lock as kl


class LockTests(unittest.TestCase):
    def test_lock_is_well_formed(self):
        lock = kl.read_lock(REPO)
        for k in ("tag", "commit", "manifest_sha256"):
            self.assertTrue(lock.get(k), k)
        self.assertTrue(lock["tag"].startswith("v"))
        self.assertEqual(len(lock["commit"]), 40)
        self.assertEqual(len(lock["manifest_sha256"]), 64)

    def test_kit_source_is_gitignored(self):
        gi = (REPO / ".gitignore").read_text(encoding="utf-8")
        self.assertIn("vendor/ipe_web_kit/", gi)
        self.assertIn("vendor/_kit_src/", gi)


if __name__ == "__main__":
    unittest.main()
