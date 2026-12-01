"""Offline tests for scripts/euft.py: the API call is replaced by saved responses (no network)."""
import contextlib, io, json, pathlib, sys, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/euft/scripts"))
import euft  # noqa: E402

FIX = pathlib.Path(__file__).parent / "fixtures"


def run(fn, *a):
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        fn(*a)
    return out.getvalue()


class TestEuft(unittest.TestCase):
    def test_topic_links_are_lowercase(self):
        self.assertTrue(euft.topic_url("HORIZON-CL2-2027-01-HERITAGE-06").endswith("/horizon-cl2-2027-01-heritage-06"))

    def test_g_reads_lists_and_values(self):
        self.assertEqual(euft.g({"a": ["x", "y"], "b": "z", "c": []}, "a"), "x")
        self.assertEqual(euft.g({"b": "z"}, "b"), "z")
        self.assertEqual(euft.g({"c": []}, "c"), "")

    def test_org_reports_gaps(self):
        euft.call = lambda *a, **k: json.loads((FIX / "org.json").read_text())
        out = run(euft.org, ["000000000"])
        self.assertIn("Lumen Rural Labs", out)
        self.assertIn("Declared (not validated)", out)
        self.assertIn("no VAT in the public record", out)
        self.assertIn("no keywords", out)
        self.assertIn("no partner-search offer", out)

    def test_search_drops_stale_topics(self):
        euft.call = lambda *a, **k: json.loads((FIX / "search.json").read_text())
        out = run(euft.search, "example")
        self.assertIn("HORIZON-CL6-2099-01-EXAMPLE-01", out)
        self.assertNotIn("STALE", out)
        self.assertIn("1 stale entries dropped", out)


if __name__ == "__main__":
    unittest.main()
