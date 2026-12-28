import os, sys, tempfile, unittest
from unittest import mock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "stock-study", "scripts"))
import lists as l
import rank as k


class Lists(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup)
        for m in (mock.patch.object(l, "MINE", t.name), mock.patch.object(l, "fetch", self.fake)): m.start(); self.addCleanup(m.stop)

    def fake(self, s):
        if s == "NOPE.NS": raise l.DataError("no such stock")
        return []

    def test_add_and_remove(self):
        l.change("new", "mine", ["reliance", "TCS.NS"])
        l.change("add", "mine", ["INFY.NS", "TCS.NS"])
        self.assertEqual(l.load("mine")["items"], ["RELIANCE.NS", "TCS.NS", "INFY.NS"])
        self.assertEqual(l.change("remove", "mine", ["tcs"])["items"], ["RELIANCE.NS", "INFY.NS"])

    def test_unknown_stock_is_not_saved(self):
        l.change("new", "mine", ["TCS"])
        with self.assertRaises(l.DataError): l.change("add", "mine", ["NOPE"])
        self.assertEqual(l.load("mine")["items"], ["TCS.NS"])

    def test_published_lists_are_protected(self):
        for c in ("add", "remove", "new"):
            with self.assertRaises(l.DataError): l.change(c, "big-2010", ["TCS.NS"])
        before = l.fingerprint(l.load("big-2010"))
        mine = l.change("new", "mine", ["DMART"], base="big-2010")
        self.assertIn("demergers", mine); self.assertNotEqual(l.fingerprint(mine), before)
        self.assertEqual(l.fingerprint(l.load("big-2010")), before)

    def test_documented_commands(self):
        with mock.patch.object(k, "fund", lambda c: None), mock.patch("builtins.print"):
            l.main(["new", "myfunds", "--funds", "148703", "120716"]); l.main(["new", "mine", "--from", "big-2010"])
        self.assertEqual(l.load("myfunds")["items"], [148703, 120716]); self.assertEqual(len(l.load("mine")["items"]), 44)

    def test_bad_names(self):
        for n in ("../x", "A b", ""):
            with self.assertRaises(l.DataError): l.load(n)

    def test_paper_trial_list_is_locked(self):
        self.assertEqual(l.fingerprint(l.load("paper-trial-1")), "29f5410b")

    def test_every_published_list_loads_without_repeats(self):
        for f in os.listdir(l.BUILTIN):
            i = l.load(f[:-5])["items"]; self.assertEqual(len(i), len(set(i)))

    def test_small_list_is_refused(self):
        with self.assertRaises(l.DataError): k.stock_test({"A": []})

    def test_unchecked_jump_is_left_out(self):
        rows = [("2010-%02d-%02d" % (m, d), 100 if m < 6 else 200) for m in range(1, 13) for d in range(1, 28)]
        with mock.patch.object(k, "fetch", lambda s: rows):
            lst = {"items": ["A"]}; self.assertEqual(k.load_stocks(lst)[0], {})
            self.assertIn("A", k.load_stocks(dict(lst, checked_jumps=["A"]))[0])


if __name__ == "__main__":
    unittest.main()
