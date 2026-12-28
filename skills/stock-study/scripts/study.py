#!/usr/bin/env python3
"""Stock Study: indicators for a stock, and whether popular techniques really worked on it.

  study.py look RELIANCE.NS                       trend, momentum, RSI, volatility
  study.py test RELIANCE.NS TCS.NS                each technique vs just holding, after costs
  study.py test RELIANCE.NS --since 2026-12-29    paper trade: results only from that date
  study.py test --list paper-trial-1              every stock in a list

The rules are textbook versions with fixed settings. They are not tuned to look good.
Read-only. Not a recommendation. Needs the reality-check skill next to it (shared price loader).
"""
import argparse, json, math, os, random, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reality-check", "scripts"))
from reality import DataError, fetch, jumps, read_csv  # noqa: E402

COST = 0.0015   # per side: taxes and charges about 0.11%, plus slippage
WARMUP = 250
YEAR = 250


def sma(c, n):
    out, run = [None] * len(c), 0.0
    for i, x in enumerate(c):
        run += x - (c[i - n] if i >= n else 0)
        if i >= n - 1: out[i] = run / n
    return out


def rsi(c, n=14):
    """Wilder's RSI."""
    out = [None] * len(c)
    if len(c) <= n: return out
    d = [b - a for a, b in zip(c, c[1:])]
    up, dn = sum(max(x, 0) for x in d[:n]) / n, sum(max(-x, 0) for x in d[:n]) / n
    val = lambda: 50.0 if up == dn == 0 else 100 - 100 / (1 + up / dn) if dn else 100.0
    out[n] = val()
    for i in range(n, len(d)):
        up, dn = (up * (n - 1) + max(d[i], 0)) / n, (dn * (n - 1) + max(-d[i], 0)) / n
        out[i + 1] = val()
    return out


def hold_between(c, enter, leave):
    pos, on = [], 0
    for i in range(len(c)):
        if on and leave(i): on = 0
        elif not on and enter(i): on = 1
        pos.append(on)
    return pos


def signals(c):
    """1 = the rule wants to own the stock at that day's close. Uses only data up to that day."""
    s50, s200, r = sma(c, 50), sma(c, 200), rsi(c)
    return {
        "Above 200-day average": [int(b is not None and x > b) for x, b in zip(c, s200)],
        "Golden cross (50/200)": [int(b is not None and a > b) for a, b in zip(s50, s200)],
        "12-month momentum": [int(i >= YEAR and c[i] > c[i - YEAR]) for i in range(len(c))],
        "RSI dip (buy <30, sell >50)": hold_between(c, lambda i: r[i] is not None and r[i] < 30, lambda i: r[i] > 50),
        "Breakout (55-day high, 20-day low)": hold_between(
            c, lambda i: i >= 55 and c[i] > max(c[i - 55:i]), lambda i: c[i] < min(c[i - 20:i])),
    }


def run(rets, held):
    """rets[k] is a day's return; held[k] says if we owned it that day. Pays COST on each change."""
    eq = peak = 1.0; dd = 0.0; prev = 0; trades = 0
    for x, h in zip(rets, held):
        if h != prev:
            eq *= 1 - COST; trades += h
        if h: eq *= 1 + x
        prev = h
        peak = max(peak, eq); dd = min(dd, eq / peak - 1)
    return {"total": eq - 1, "cagr": eq ** (YEAR / len(rets)) - 1, "drawdown": dd, "trades": trades,
            "in_market": sum(held) / len(held)}


def backtest(rows, since=None, shuffles=200, seed=7):
    dates, c = [d for d, _ in rows], [x for _, x in rows]
    if len(c) < WARMUP + 2: raise DataError("need more than a year of prices")
    start = WARMUP
    if since:
        start = max(start, next((i for i, d in enumerate(dates) if d >= since), len(c)) - 1)
    # Decide at close i-2, buy at close i-1, earn day i's return: no peeking.
    days = range(start + 1, len(c))
    if len(days) < 1: raise DataError("no completed trading days since %s yet" % since)
    rets = [c[i] / c[i - 1] - 1 for i in days]
    hold, rnd, out = run(rets, [1] * len(rets)), random.Random(seed), {}
    half = len(rets) // 2
    for name, sig in signals(c).items():
        held = [sig[i - 2] for i in days]
        s = run(rets, held)
        if not since:
            s["halves"] = [run(rets[a:b], held[a:b])["cagr"] - run(rets[a:b], [1] * (b - a))["cagr"]
                           for a, b in ((0, half), (half, len(rets)))]
            worse = 0
            for _ in range(shuffles):  # same trades, shifted to random dates
                k = rnd.randrange(1, len(rets))
                worse += run(rets, held[k:] + held[:k])["total"] < s["total"]
            s["beats_random"] = worse / shuffles
            s["verdict"] = verdict(s, hold)
        out[name] = s
    return {"from": dates[start + 1], "to": dates[-1], "days": len(rets), "hold": hold, "techniques": out}


def verdict(s, hold):
    if s["trades"] < 5: return "Too few trades to say"
    if min(s["halves"]) > 0 and s["beats_random"] >= .95: return "Beat holding in both halves"
    if s["cagr"] > hold["cagr"]: return "Ahead, but not reliably"
    if s["drawdown"] > hold["drawdown"] * .75: return "Lower return, smaller falls"
    return "Worse than holding"


def look(rows):
    c = [x for _, x in rows]
    if len(c) < WARMUP + 2: raise DataError("need more than a year of prices")
    r = [b / a - 1 for a, b in zip(c[-61:], c[-60:])]; m = sum(r) / len(r)
    ago = lambda n: c[-1] / c[-1 - n] - 1
    s50, s200 = sma(c, 50)[-1], sma(c, 200)[-1]
    trend = "up" if c[-1] > s50 > s200 else "down" if c[-1] < s50 < s200 else "mixed"
    return {"date": rows[-1][0], "close": c[-1], "trend": trend, "vs_50d": c[-1] / s50 - 1, "vs_200d": c[-1] / s200 - 1,
            "rsi": rsi(c)[-1], "1m": ago(21), "3m": ago(63), "12m": ago(YEAR), "from_1y_high": c[-1] / max(c[-YEAR:]) - 1,
            "yearly_volatility": math.sqrt(sum((x - m) ** 2 for x in r) / (len(r) - 1) * YEAR)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["look", "test"]); p.add_argument("symbols", nargs="*")
    p.add_argument("--list", help="use a list, see lists.py")
    p.add_argument("--start", default="2010-01-01", help="ignore older prices; many are unreliable")
    p.add_argument("--allow-jumps", action="store_true", help="keep stocks with one-day moves over 35%%")
    p.add_argument("--since", help="YYYY-MM-DD"); p.add_argument("--json", action="store_true")
    p.add_argument("--csv", action="store_true", help="symbols are CSV files with date,close")
    a = p.parse_args(argv)
    if a.list:
        import lists
        try: lst = lists.load(a.list)
        except (DataError, OSError, ValueError) as e: sys.exit("error: %s" % e)
        if lst["kind"] != "stocks": sys.exit("error: %s is a list of funds. Use rank.py funds" % a.list)
        print("List: %s, updated %s, id %s" % (a.list, lst["updated"], lists.fingerprint(lst)), file=sys.stderr)
        a.symbols += [x for x in lst["items"] if x not in a.symbols]
    if not a.symbols: p.error("give a symbol or --list NAME")
    res, failed = {}, 0
    for n, sym in enumerate(a.symbols):
        try:
            if n and not a.csv: time.sleep(.5)
            rows = read_csv(sym) if a.csv else fetch(sym)
            rows = [r for r in rows if r[0] >= a.start]
            bad = jumps(rows)
            if bad and not a.allow_jumps:
                raise DataError("price jumped %+.0f%% on %s, which may be bad data. Check it, then use --allow-jumps" % (bad[0][1] * 100, bad[0][0]))
            res[sym] = look(rows) if a.command == "look" else backtest(rows, a.since)
        except (DataError, OSError, ValueError) as e:
            failed += 1; print("%s: skipped, %s" % (sym, e), file=sys.stderr)
    if not res: sys.exit("error: no results")
    if a.json: print(json.dumps(res)); return
    pc = lambda x: "%+.1f%%" % (x * 100)
    for sym, r in res.items():
        if a.command == "look":
            print("%s on %s: close %.2f, trend %s" % (sym, r["date"], r["close"], r["trend"]))
            print("  vs 50-day %s | vs 200-day %s | RSI %.0f | 1m %s | 3m %s | 12m %s | from 1-year high %s | volatility %.0f%% a year" % (
                pc(r["vs_50d"]), pc(r["vs_200d"]), r["rsi"], pc(r["1m"]), pc(r["3m"]), pc(r["12m"]), pc(r["from_1y_high"]), r["yearly_volatility"] * 100))
            continue
        key = "total" if a.since else "cagr"
        print("%s, %s to %s (%d days), %s after costs" % (sym, r["from"], r["to"], r["days"], "total return" if a.since else "return a year"))
        print("  %-36s %8s  worst fall %s" % ("Just holding", pc(r["hold"][key]), pc(r["hold"]["drawdown"])))
        for name, s in r["techniques"].items():
            print("  %-36s %8s  worst fall %s  trades %d  %s" % (name, pc(s[key]), pc(s["drawdown"]), s["trades"], s.get("verdict", "")))
    if a.command == "test" and not a.since and len(res) > 1:
        print("\nAcross %d stocks" % len(res))
        for name in next(iter(res.values()))["techniques"]:
            t = [(r["techniques"][name], r["hold"]) for r in res.values()]
            print("  %-36s beat holding on %d of %d | reliable on %d | smaller worst fall on %d" % (
                name, sum(s["cagr"] > h["cagr"] for s, h in t), len(t),
                sum(s["verdict"].startswith("Beat") for s, _ in t), sum(s["drawdown"] > h["drawdown"] for s, h in t)))
    print("\nPast results, not a forecast or a recommendation. Idle cash earns 0%%. Tax and fixed demat charges not included.%s" % (
        "" if a.command == "look" else " Stocks picked today are survivors, which flatters every result."))


if __name__ == "__main__":
    main()
