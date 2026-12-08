import os
import tempfile
import time
import unittest

from backup_rotate import collect, plan


class PlanTest(unittest.TestCase):
    def setUp(self):
        self.now = 1_800_000_000
        # entries newest-first, one per day
        self.entries = [
            (self.now - i * 86400, f"/b/backup-{i}.tar.gz") for i in range(10)
        ]

    def test_keep_newest_n(self):
        kept, doomed = plan(self.entries, keep=3, max_age_days=None, now=self.now)
        self.assertEqual(len(kept), 3)
        self.assertEqual(len(doomed), 7)
        self.assertIn("/b/backup-0.tar.gz", kept)

    def test_max_age(self):
        kept, doomed = plan(self.entries, keep=10, max_age_days=4, now=self.now)
        self.assertEqual(len(kept), 5)  # ages 0..4 days survive
        self.assertEqual(len(doomed), 5)

    def test_newest_always_kept(self):
        old = [(self.now - 999 * 86400, "/b/only.tar.gz")]
        kept, doomed = plan(old, keep=1, max_age_days=1, now=self.now)
        self.assertEqual(kept, ["/b/only.tar.gz"])
        self.assertEqual(doomed, [])


class CollectTest(unittest.TestCase):
    def test_pattern_and_symlink_skip(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ("a.tar.gz", "b.tar.gz", "notes.txt"):
                with open(os.path.join(tmp, name), "w") as fh:
                    fh.write("x")
            os.symlink(os.path.join(tmp, "a.tar.gz"), os.path.join(tmp, "link.tar.gz"))
            os.utime(os.path.join(tmp, "a.tar.gz"), (time.time() - 100,) * 2)
            found = [os.path.basename(p) for _, p in collect(tmp, "*.tar.gz")]
            self.assertEqual(found, ["b.tar.gz", "a.tar.gz"])


if __name__ == "__main__":
    unittest.main()
