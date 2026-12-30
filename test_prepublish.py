import unittest

from make_sample import GOOD, SHARED, page
from prepublish import check


class CheckTest(unittest.TestCase):
    def test_good_draft_passes(self):
        self.assertEqual(check({"a/x.html": page("How to fix a tap", GOOD, SHARED)}), [])

    def test_placeholder_and_link(self):
        out = " ".join(check({"a/x.html": page("How to fix a tap", GOOD, "Hello {{city}}", "#")}))
        self.assertIn("leftover placeholder", out)
        self.assertIn("placeholder link", out)

    def test_duplicate_only_across_sites(self):
        draft = page("How to fix a tap", GOOD, SHARED)
        self.assertEqual(check({"a/x.html": draft, "a/y.html": draft}), [])
        self.assertIn("two sites", check({"a/x.html": draft, "b/x.html": draft})[0])


if __name__ == "__main__":
    unittest.main()
