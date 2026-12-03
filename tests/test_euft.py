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
        self.assertIn("cascade funding by EXAMPLE: Open call 2", out)
        self.assertIn("/competitive-calls-cs/17001", out)
        self.assertNotIn("example.org/empty", out)

    def test_tenders_keep_only_future_dates(self):
        euft.call = lambda *a, **k: json.loads((FIX / "tenders.json").read_text())
        out = run(euft.tenders, "example")
        self.assertEqual(out.count("Live tender"), 1)
        self.assertIn("tender by (other lots: 2099-03-01) | Example Agency | EUR 600,000 | ref EX/2099/OP/0001", out)
        self.assertIn("register interest by | buyer: see the notice | value not given | ref abc-EXA", out)
        self.assertNotIn("Old tender", out)
        self.assertNotIn("Undated", out)
        self.assertIn("2 live calls for tenders", out)
        self.assertIn("2 past or undated entries dropped", out)

    def test_tenders_all_shows_everything(self):
        euft.call = lambda *a, **k: json.loads((FIX / "tenders.json").read_text())
        out = run(euft.tenders, "example", True)
        self.assertIn("Old tender", out)
        self.assertIn("no date given", out)


if __name__ == "__main__":
    unittest.main()
