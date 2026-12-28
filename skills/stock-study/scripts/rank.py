#!/usr/bin/env python3
"""Strongest-stocks test: does buying the best performers, and swapping monthly, beat owning them all?

  rank.py stocks [--list NAME]     stocks from a list (default: big-2010, which includes ones that later collapsed)
  rank.py funds  [--list NAME]     real index funds, after fees (default: momentum-funds; NAVs from mfapi.in)

Lists are plain files you can change: see lists.py.

Rule, fixed before testing: at month end rank by return over 12 months, skipping the latest month.
Own the top 10 equally. Trade at the next close. Pay 0.15% each way. Read-only. Not a recommendation.
"""
import argparse, bisect, json, os, random, sys, time, urllib.request
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "reality-check", "scripts"))
from reality import CACHE, DataError, clean, fetch, jumps  # noqa: E402
import lists  # noqa: E402

COST, TOP, LONG, SKIP, YEAR = 0.0015, 10, 250, 21, 250


def table(prices, demergers=None):
    """{name: rows} -> dates and, per name, a growth index.
    On a demerger day the price drops because holders got shares in a new company, so that day counts as 0%."""
    skip = {(n, d) for n, days in (demergers or {}).items() for d in days}
    dates = sorted({d for rows in prices.values() for d, _ in rows})
    out = {}
    for n, rows in prices.items():
        got, last, idx, line = dict(rows), None, 1.0, []
        for d in dates:
            p = got.get(d)
            if p is not None:
                if last is not None and (n, d) not in skip: idx *= p / last
                last = p
            line.append(idx if last is not None else None)
        out[n] = line
    return dates, out


def month_ends(dates):
    return [i for i in range(len(dates) - 1) if dates[i][:7] != dates[i + 1][:7]]


def strongest(tab, i, top):
    ok = [(tab[n][i - SKIP] / tab[n][i - LONG], n) for n in tab if i >= LONG and tab[n][i - LONG] is not None]
    return [n for _, n in sorted(ok, reverse=True)[:top]]


def simulate(tab, dates, pick, cost=COST):
    """pick(i) uses data up to day i; we trade at close i+1. Returns daily value of 1 rupee."""
    ends = [i for i in month_ends(dates) if i >= LONG and i + 1 < len(dates)]
    w, eq, curve, turn = {}, 1.0, [1.0], 0.0
    trade = {i + 1: i for i in ends}
    for t in range(ends[0] + 1, len(dates)):
        if w:
            g = {n: x * tab[n][t] / tab[n][t - 1] for n, x in w.items()}
            tot = sum(g.values()); eq *= tot; w = {n: x / tot for n, x in g.items()}
            curve.append(eq)
        if t in trade:
            names = pick(trade[t]); new = {n: 1 / len(names) for n in names}
            moved = sum(abs(new.get(n, 0) - w.get(n, 0)) for n in set(new) | set(w))
            eq *= 1 - cost * moved; curve[-1] = eq; turn += moved / 2; w = new
    return dates[ends[0] + 1], curve, turn


def stats(curve, years):
    peak = curve[0]; dd = 0
    for x in curve: peak = max(peak, x); dd = min(dd, x / peak - 1)
    return {"cagr": (curve[-1] / curve[0]) ** (1 / years) - 1, "worst_fall": dd}


def years(a, b):
    return (date.fromisoformat(b) - date.fromisoformat(a)).days / 365.25


def stock_test(prices, top=TOP, shuffles=300, seed=7, demergers=None):
    if len(prices) < 2 * top:
        raise DataError("the list needs at least %d usable stocks to pick %d from; it has %d" % (2 * top, top, len(prices)))
    dates, tab = table(prices, demergers)
    everyone = lambda i: [n for n in tab if tab[n][i - LONG] is not None]
    start, mom, turn = simulate(tab, dates, lambda i: strongest(tab, i, top))
    _, base, _ = simulate(tab, dates, everyone)
    y, h = years(start, dates[-1]), len(mom) // 2
    res = {"from": start, "to": dates[-1], "stocks": len(tab), "momentum": stats(mom, y), "own_all": stats(base, y),
           "swapped_per_year": turn / y,
           "halves": [stats(mom[a:b], (b - a) / YEAR)["cagr"] - stats(base[a:b], (b - a) / YEAR)["cagr"]
                      for a, b in ((0, h), (h, len(mom)))]}
    free = simulate(tab, dates, lambda i: strongest(tab, i, top), 0)[1][-1]
    rnd = random.Random(seed)
    res["beats_random"] = sum(monthly(tab, dates, lambda i: rnd.sample(everyone(i), top)) < free for _ in range(shuffles)) / shuffles if shuffles else None
    return res


def monthly(tab, dates, pick):
    """Fast no-cost version of simulate: only the final value."""
    ends = [i for i in month_ends(dates) if i >= LONG and i + 1 < len(dates)]
    eq = 1.0
    for a, b in zip(ends, ends[1:] + [len(dates) - 2]):
        if b > a:
            names = pick(a); eq *= sum(tab[n][b + 1] / tab[n][a + 1] for n in names) / len(names)
    return eq


def fund(code):
    path = os.path.join(CACHE, "fund_%d.json" % code)
    if not (os.path.exists(path) and time.time() - os.path.getmtime(path) < 86400):
        req = urllib.request.Request("https://api.mfapi.in/mf/%d" % code, headers={"User-Agent": "Mozilla/5.0"})
        for attempt in (1, 2, 3):
            try:
                with urllib.request.urlopen(req, timeout=20) as r: d = json.load(r)
                break
            except Exception as e:
                if attempt == 3: raise DataError("could not get fund %d (%s)" % (code, e))
        if not d.get("data"): raise DataError("no fund found with code %d" % code)
        os.makedirs(CACHE, exist_ok=True)
        with open(path, "w") as f: json.dump(d, f)
    with open(path) as f: d = json.load(f)
    iso = lambda s: "-".join(reversed(s.split("-")))
    return d["meta"]["scheme_name"], clean([(iso(x["date"]), float(x["nav"])) for x in d["data"] if float(x["nav"]) > 0])


def load_stocks(lst, start="2010-01-01"):
    """Prices for a list. A stock with a sudden jump nobody has checked is left out and named."""
    known, prices, left = lst.get("demergers", {}), {}, []
    for n in lst["items"]:
        try:
            rows = [r for r in fetch(n) if r[0] >= start]
        except DataError as e:
            left.append("%s (%s)" % (n, str(e)[:60])); continue
        odd = [j[0] for j in jumps(rows) if j[0] not in known.get(n, [])]
        if odd and n not in lst.get("checked_jumps", []): left.append("%s (sudden jump on %s)" % (n, odd[0]))
        elif len(rows) <= LONG: left.append("%s (too little history)" % n)
        else: prices[n] = rows
    return prices, left


def fund_test(funds):
    start, end = max(r[0][0] for _, r in funds), min(r[-1][0] for _, r in funds)
    y, out = years(start, end), []
    for name, rows in funds:
        c = [v for d, v in rows if start <= d <= end]; ds = [d for d, _ in rows]
        at = lambda d: rows[bisect.bisect_right(ds, d) - 1][1]
        yearly = {k: at(min("%d-12-31" % k, end)) / at(max("%d-12-31" % (k - 1), start)) - 1 for k in range(int(start[:4]), int(end[:4]) + 1)}
        out.append(dict(stats(c, y), name=name, by_year=yearly))
    return start, end, out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("command", choices=["stocks", "funds"]); p.add_argument("--list")
    a = p.parse_args(argv); pc = lambda x: "%+.1f%%" % (x * 100)
    try:
        name = a.list or {"stocks": "big-2010", "funds": "momentum-funds"}[a.command]
        lst = lists.load(name)
        if lst["kind"] != a.command: raise DataError("%s is a list of %s, not %s" % (name, lst["kind"], a.command))
        print("List: %s, %d items, updated %s, id %s" % (name, len(lst["items"]), lst["updated"], lists.fingerprint(lst)))
        if a.command == "funds":
            if len(lst["items"]) < 2: raise DataError("the list needs at least two funds")
            start, end, out = fund_test([fund(c) for c in lst["items"]])
            print("Real funds, after fees, %s to %s" % (start, end))
            for f in out:
                print("  %-62s %s a year  worst fall %s\n     %s" % (f["name"][:62], pc(f["cagr"]), pc(f["worst_fall"]),
                      "  ".join("%d %s" % (k, pc(v)) for k, v in f["by_year"].items())))
        else:
            prices, left = load_stocks(lst)
            for x in left: print("  Left out: " + x)
            r = stock_test(prices, demergers=lst.get("demergers"))
            print("%d stocks, %s to %s, after costs" % (r["stocks"], r["from"], r["to"]))
            for k, l in (("momentum", "Strongest 10, swapped monthly"), ("own_all", "Own all of them equally")):
                print("  %-32s %s a year  worst fall %s" % (l, pc(r[k]["cagr"]), pc(r[k]["worst_fall"])))
            print("  Gap by half: %s / %s a year | portfolio replaced %.1f times a year" % (pc(r["halves"][0]), pc(r["halves"][1]), r["swapped_per_year"]))
            print("  Before costs, beat %.0f%% of random 10-stock picks" % (r["beats_random"] * 100))
    except (DataError, OSError, ValueError, KeyError) as e:
        sys.exit("error: %s" % e)
    print("\nPast results, not a forecast or a recommendation. Tax not included.")


if __name__ == "__main__":
    main()
