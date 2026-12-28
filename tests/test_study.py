import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "skills", "stock-study", "scripts"))
import study as t


def rows(c):
    return [("%04d-%02d-%02d" % (2000 + i // 336, i // 28 % 12 + 1, i % 28 + 1), x) for i, x in enumerate(c)]


class Study(unittest.TestCase):
    def test_sma(self):
        self.assertEqual(t.sma([1, 2, 3, 4], 2), [None, 1.5, 2.5, 3.5])

    def test_rsi_by_hand(self):
        r = t.rsi([10, 11, 10, 12], 2)            # start avg up .5 down .5, then up 1.25 down .25
        self.assertAlmostEqual(r[2], 50); self.assertAlmostEqual(r[3], 100 - 100 / 6)
        self.assertEqual(t.rsi([1] * 20)[-1], 50)

    def test_run_costs_and_fall(self):
        s = t.run([.10, -.50, .20], [1, 1, 0]); k = 1 - t.COST
        self.assertAlmostEqual(s["total"], k * 1.1 * .5 * k - 1)
        self.assertEqual(s["trades"], 1); self.assertLess(s["drawdown"], -.49)

    def test_no_peeking(self):
        """Changing the future must not change any earlier signal."""
        import random
        g = random.Random(1); c = [100.0]
        for _ in range(600): c.append(c[-1] * (1 + g.gauss(0, .02)))
        a, b = t.signals(c), t.signals(c[:450] + [x * 3 for x in c[450:]])
        for name in a: self.assertEqual(a[name][:450], b[name][:450], name)

    def test_trades_a_day_after_the_signal(self):
        # Flat, then one jump: a rule that reacts to the jump must not earn it.
        c = [100.0] * 300 + [200.0] * 50
        s = t.backtest(rows(c), shuffles=1)["techniques"]["Above 200-day average"]
        self.assertAlmostEqual(s["total"], -t.COST)

    def test_since_starts_on_that_day(self):
        x = rows([100 + i * .1 for i in range(400)])
        r = t.backtest(x, since=x[390][0])
        self.assertEqual((r["from"], r["days"]), (x[390][0], 10))
        with self.assertRaises(t.DataError): t.backtest(x, since="2999-01-01")

    def test_flags_bad_prices(self):
        from reality import jumps
        self.assertEqual([d for d, _ in jumps([("a", 100), ("b", 437), ("c", 100), ("d", 110)])], ["b", "c"])

    def test_look(self):
        r = t.look(rows([100 + i for i in range(400)]))
        self.assertEqual((r["trend"], r["rsi"], r["from_1y_high"]), ("up", 100, 0))


if __name__ == "__main__":
    unittest.main()
