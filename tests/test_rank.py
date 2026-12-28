import os, sys, unittest
from datetime import date, timedelta
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "stock-study", "scripts"))
import rank as k


def series(rates, n=700):
    d0 = date(2010, 1, 1)
    return {s: [((d0 + timedelta(i)).isoformat(), 100 * (1 + r) ** i) for i in range(n)] for s, r in rates.items()}


class Rank(unittest.TestCase):
    def test_picks_strongest_and_skips_last_month(self):
        dates, tab = k.table(series({"A": .001, "B": .002, "C": 0}))
        self.assertEqual(k.strongest(tab, 400, 2), ["B", "A"])
        tab["C"] = [x * (50 if i > 385 else 1) for i, x in enumerate(tab["C"])]   # jump inside the skipped month
        self.assertEqual(k.strongest(tab, 400, 2), ["B", "A"])

    def test_steady_winner_by_hand(self):
        dates, tab = k.table(series({"A": .001, "B": .002}))
        _, c, turn = k.simulate(tab, dates, lambda i: k.strongest(tab, i, 1))
        self.assertAlmostEqual(c[-1], (1 - k.COST) * 1.002 ** (len(c) - 1)); self.assertAlmostEqual(turn, .5)

    def test_no_peeking(self):
        a = series({"A": .001, "B": .002}); dates, t1 = k.table(a)
        b = {n: r[:401] + [(d, p * 9) for d, p in r[401:]] for n, r in a.items()}
        self.assertEqual(k.strongest(t1, 400, 1), k.strongest(k.table(b)[1], 400, 1))

    def test_fast_version_matches(self):
        dates, tab = k.table(series({"A": .001, "B": .002, "C": -.001}))
        pick = lambda i: k.strongest(tab, i, 1)
        self.assertAlmostEqual(k.monthly(tab, dates, pick), k.simulate(tab, dates, pick, 0)[1][-1])

    def test_demerger_day_is_neutral(self):
        _, t = k.table({"TMPV": [("2025-10-13", 100), ("2025-10-14", 60), ("2025-10-15", 66)]}, {"TMPV": ["2025-10-14"]})
        self.assertAlmostEqual(t["TMPV"][-1], 1.1)

    def test_funds(self):
        a = ("A", [("2024-12-31", 100), ("2025-12-31", 110), ("2026-12-31", 121)]); s, e, o = k.fund_test([a, a])
        self.assertAlmostEqual(o[0]["cagr"], .10, 3); self.assertAlmostEqual(o[0]["by_year"][2026], .10)


if __name__ == "__main__":
    unittest.main()
