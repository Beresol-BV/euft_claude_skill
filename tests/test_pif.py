"""Tests for scripts/pif.py: the rules that stop a profile from being built, and the HTML it writes."""
import copy, json, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/euft/scripts"))
import pif  # noqa: E402

EXAMPLE = json.loads((ROOT / "skills/euft/templates/pif.example.json").read_text())


class TestPif(unittest.TestCase):
    def test_example_passes(self):
        self.assertEqual(pif.check(EXAMPLE), [])

    def test_todo_reported_by_field(self):
        d = copy.deepcopy(EXAMPLE); d["org"]["vat"] = "TODO: from the VAT certificate"
        self.assertTrue(any(p.startswith("org.vat: TODO") for p in pif.check(d)))

    def test_comment_keys_ignored(self):
        d = copy.deepcopy(EXAMPLE); d["_note"] = "TODO in a comment is fine"
        self.assertEqual(pif.check(d), [])

    def test_em_dash_refused(self):
        d = copy.deepcopy(EXAMPLE); d["lead"] = "Open data \u2014 for everyone"
        self.assertIn("em dash in the text", pif.check(d))

    def test_form_limits(self):
        d = copy.deepcopy(EXAMPLE); d["achievements"] = d["achievements"] * 2
        self.assertTrue(any("the form takes 5" in p for p in pif.check(d)))

    def test_required_org_fields(self):
        d = copy.deepcopy(EXAMPLE); d["org"]["pic"] = ""
        self.assertIn("org.pic missing", pif.check(d))

    def test_html_two_pages_and_escaping(self):
        d = copy.deepcopy(EXAMPLE); d["what"] = "Tools <script>x</script> for **rural** areas, see [site](https://example.org)."
        h = pif.build(d, ROOT / "skills/euft/templates")
        self.assertEqual(h.count('<div class="page">'), 2)
        self.assertNotIn("<script>", h)
        self.assertIn("<b>rural</b>", h)
        self.assertIn('<a href="https://example.org">site</a>', h)


if __name__ == "__main__":
    unittest.main()
