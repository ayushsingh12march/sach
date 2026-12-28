import contextlib, io, os, sys, tempfile, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "reality-check", "scripts"))
import reality as r


class Windows(unittest.TestCase):
    C = [100, 110, 99, 99, 108.9]          # daily: +10%, -10%, 0%, +10%

    def test_one_day_by_hand(self):
        s = r.windows(self.C, 1, .10)
        self.assertEqual((s["windows"], s["up"], s["down"]), (4, 2, 1))
        self.assertAlmostEqual(s["best"], .10); self.assertAlmostEqual(s["worst"], -.10)

    def test_two_days_by_hand(self):
        # 100->110,99 up | 110->99,99 down | 99->99,108.9 up
        s = r.windows(self.C, 2, .10)
        self.assertEqual((s["windows"], s["up"], s["down"], s["separate"]), (3, 2, 1, 2))

    def test_touch_counts_even_if_it_falls_back(self):
        self.assertEqual(r.windows([100, 120, 100], 2, .15)["up"], 1)

    def test_too_short(self):
        with self.assertRaises(r.DataError): r.windows([1, 2], 5, .1)


class Range(unittest.TestCase):
    def closes(self):                      # daily moves of -10%, -9% ... +10%: 21 in all
        c = [100.0]
        for k in range(-10, 11): c.append(c[-1] * (1 + k / 100))
        return c

    def test_by_hand(self):
        s = r.spread(self.closes(), 1)
        for key, want in (("worst", -.10), ("bad", -.09), ("low", -.05), ("middle", 0), ("high", .05), ("good", .09), ("best", .10)):
            self.assertAlmostEqual(s[key], want, msg=key)
        self.assertEqual(s["windows"], 21); self.assertAlmostEqual(s["rose"], 10 / 21)

    def test_too_short(self):
        with self.assertRaises(r.DataError): r.spread([1, 2, 3], 1)

    def test_text_and_card(self):
        rows = [("2026-01-%02d" % (i + 1), c) for i, c in enumerate(self.closes())]
        s, out = r.range_report(12345, 1, "The Nifty 50", rows)
        self.assertIn("+9.00% (+1,111)", out[1]); self.assertIn("-9.00% (-1,111)", out[3])
        self.assertNotIn("1,111", r.range_card(1, "The Nifty 50", s))


class Rest(unittest.TestCase):
    def test_years(self):
        self.assertAlmostEqual(r.years_needed(1.21, .10), 2)

    def test_never_and_tiny(self):
        self.assertEqual(r.odds(0, 100), "never")
        self.assertIn("<0.1%", r.odds(1, 5000))

    def test_card_has_no_money(self):
        s = r.windows([100, 110, 99], 1, .1)
        c = r.card(.1, 1, "Nifty", s)
        for bad in ("30000", "33000", "Rs", "\u20b9"): self.assertNotIn(bad, c)

    def test_yahoo_skips_gaps_and_uses_adjusted(self):
        d = {"chart": {"result": [{"meta": {"gmtoffset": 19800}, "timestamp": [1766979900, 1767066300, 1767152700],
             "indicators": {"quote": [{"close": [200, 1, 101]}], "adjclose": [{"adjclose": [100, None, 101]}]}}]}}
        self.assertEqual([c for _, c in r.parse_yahoo(d)], [100, 101])

    def run_cli(self, *args):
        out, err = io.StringIO(), io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
            try: r.main(list(args)); code = 0
            except SystemExit as e: code = e.code
        return code, out.getvalue()

    def test_cli(self):
        with tempfile.TemporaryDirectory() as t:
            p = os.path.join(t, "p.csv")
            with open(p, "w") as f: f.write("Date,Close\n2026-01-03,99\n2026-01-01,100\n2026-01-02,110\n")
            code, out = self.run_cli("--have", "100", "--want", "110", "--days", "1", "--csv", p)
            self.assertEqual(code, 0); self.assertIn("50.0% of the time (1 of 2)", out)
            self.assertIn("too little history", out)
            self.assertTrue(self.run_cli("--have", "100", "--want", "90", "--days", "1", "--csv", p)[0])
            self.assertTrue(self.run_cli("--have", "1", "--want", "2", "--days", "0", "--csv", p)[0])
            self.assertTrue(self.run_cli("--have", "1", "--want", "2", "--days", "1", "--csv", p + "x")[0])


if __name__ == "__main__":
    unittest.main()
