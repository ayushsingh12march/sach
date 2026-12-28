#!/usr/bin/env python3
"""Reality Check: how often has the market made the gain you want, in the time you have?

  reality.py --have 30000 --want 33000 --days 1        is this goal realistic?
  reality.py --have 30000 --days 1                     what could it become? (a range)
  reality.py --have 30000 --want 33000 --days 21 --symbol RELIANCE.NS
  reality.py --have 100 --want 110 --days 5 --csv prices.csv      (columns: date,close)

--days is trading days (1 = one day, about 21 = a month, 250 = a year).
Read-only. Standard library only. History is not a forecast.
"""
import argparse, csv, json, math, os, sys, time, urllib.parse, urllib.request
from datetime import datetime, timedelta, timezone

CACHE = os.path.expanduser("~/.cache/sach")
YEAR = 250


class DataError(Exception):
    pass


def windows(closes, days, gain):
    """Look at every start day. Did any close in the next `days` days reach +gain? Or -gain?"""
    if days < 1:
        raise ValueError("days must be at least 1")
    total = up = down = 0
    best, worst = -math.inf, math.inf
    for i in range(len(closes) - days):
        base, ahead = closes[i], closes[i + 1:i + days + 1]
        hi, lo = max(ahead) / base - 1, min(ahead) / base - 1
        total += 1
        up += hi >= gain - 1e-12
        down += lo <= -gain + 1e-12
        end = ahead[-1] / base - 1
        best, worst = max(best, end), min(worst, end)
    if not total:
        raise DataError("not enough price history for %d days" % days)
    return {"windows": total, "separate": len(closes[1:]) // days, "up": up, "down": down,
            "best": best, "worst": worst}


def spread(closes, days):
    """Where a holding ended up after `days` days, for every start day, from worst to best."""
    if days < 1:
        raise ValueError("days must be at least 1")
    r = sorted(b / a - 1 for a, b in zip(closes, closes[days:]))
    if len(r) < 20:
        raise DataError("not enough price history for a range over %d days" % days)
    at = lambda p: r[int(p * (len(r) - 1) + 1e-9)]
    return {"windows": len(r), "separate": (len(closes) - 1) // days, "bad": at(.05), "low": at(.25),
            "middle": at(.5), "high": at(.75), "good": at(.95), "worst": r[0], "best": r[-1],
            "rose": sum(x > 0 for x in r) / len(r)}


def years_needed(ratio, rate):
    return math.log(ratio) / math.log(1 + rate)


def read_csv(path):
    rows = []
    with open(path, newline="", encoding="utf-8-sig") as f:
        for r in csv.DictReader(f):
            r = {(k or "").strip().lower(): v for k, v in r.items()}
            if r.get("date") and r.get("close"):
                rows.append((r["date"][:10], float(r["close"].replace(",", ""))))
    return clean(rows)


def clean(rows):
    rows = sorted(dict(rows).items())
    if any(not math.isfinite(c) or c <= 0 for _, c in rows):
        raise DataError("prices must be positive numbers")
    if len(rows) < 2:
        raise DataError("no usable prices found")
    return rows


def jumps(rows, limit=.35):
    """One-day moves too big to trust without checking: often a bad price or a missed split."""
    return [(b[0], b[1] / a[1] - 1) for a, b in zip(rows, rows[1:]) if abs(b[1] / a[1] - 1) > limit]


def parse_yahoo(doc):
    res = doc["chart"]["result"][0]
    ind = res["indicators"]
    adj = (ind.get("adjclose") or [{}])[0].get("adjclose") or ind["quote"][0]["close"]
    off = timedelta(seconds=res["meta"].get("gmtoffset", 19800))
    day = lambda t: (datetime.fromtimestamp(t, timezone.utc) + off).strftime("%Y-%m-%d")
    return clean([(day(t), c) for t, c in zip(res["timestamp"], adj) if c])


def fetch(symbol):
    path = os.path.join(CACHE, "".join(c if c.isalnum() else "_" for c in symbol) + ".csv")
    if os.path.exists(path) and time.time() - os.path.getmtime(path) < 86400:
        return read_csv(path)
    url = "https://query1.finance.yahoo.com/v8/finance/chart/%s?period1=0&period2=%d&interval=1d" % (
        urllib.parse.quote(symbol), time.time())
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=20) as r:
            rows = parse_yahoo(json.load(r))
    except DataError:
        raise
    except Exception as e:
        raise DataError("could not get prices for %s (%s). Use --csv with date,close columns." % (symbol, e))
    today = (datetime.now(timezone.utc) + timedelta(seconds=19800)).strftime("%Y-%m-%d")
    rows = clean([r for r in rows if r[0] < today])  # drop today's unfinished bar
    os.makedirs(CACHE, exist_ok=True)
    with open(path, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["date", "close"]); w.writerows(rows)
    return rows


def odds(n, total):
    if not n:
        return "never"
    p = 100 * n / total
    return "%s%% of the time (%s of %s)" % ("<0.1" if p < 0.1 else "%.1f" % p, format(n, ","), format(total, ","))


def verdict(n, total):
    p = n / total
    if n == 0: return "Not once in this history."
    if p < 0.01: return "Extremely rare."
    if p < 0.10: return "Rare."
    if p < 0.35: return "Possible, but don't count on it."
    return "This has happened fairly often. The falls matter just as much."


def span(y):
    return "%.0f months" % (y * 12) if y < 2 else "%.1f years" % y


def report(have, want, days, name, rows):
    gain = want / have - 1
    s = windows([c for _, c in rows], days, gain)
    t = "1 trading day" if days == 1 else "%d trading days" % days
    out = [verdict(s["up"], s["windows"]),
           "You need %+.1f%% in %s." % (gain * 100, t),
           "%s reached that: %s." % (name, odds(s["up"], s["windows"])),
           "%s fell that much: %s." % (name, odds(s["down"], s["windows"])),
           "Best and worst result over %s: %+.1f%% / %+.1f%%." % (t, s["best"] * 100, s["worst"] * 100),
           "At a steady 8-12%% a year (not guaranteed) it takes about %s to %s." % (
               span(years_needed(1 + gain, .12)), span(years_needed(1 + gain, .08))),
           "Data: daily closes, %s to %s. Past results, not a forecast. Costs and tax not included." % (
               rows[0][0], rows[-1][0])]
    if days > 1:
        out.append("Note: windows overlap; only about %d are fully separate." % s["separate"])
    if s["separate"] < 30:
        out.append("Warning: too little history for this deadline. Treat the odds as a rough guide.")
    return s, gain, out


def range_report(have, days, name, rows):
    s = spread([c for _, c in rows], days)
    t = "1 trading day" if days == 1 else "%d trading days" % days
    m = lambda x: "%+.2f%% (%s%s)" % (x * 100, "+" if x >= 0 else "-", format(abs(round(have * x)), ","))
    out = ["Nobody can tell you what it will make. Here is what %s usually did in %s." % (
               name[0].lower() + name[1:] if name.startswith("The ") else name, t),
           "Very good (best 1 in 20): %s or better." % m(s["good"]),
           "Typical (middle half): %s to %s." % (m(s["low"]), m(s["high"])),
           "Very bad (worst 1 in 20): %s or worse." % m(s["bad"]),
           "Best and worst ever here: %s / %s." % (m(s["best"]), m(s["worst"])),
           "It ended higher %.0f%% of the time (%s periods)." % (s["rose"] * 100, format(s["windows"], ",")),
           "Data: daily closes, %s to %s. Past results, not a forecast. Costs and tax not included." % (
               rows[0][0], rows[-1][0])]
    if days > 1:
        out.append("Note: periods overlap; only about %d are fully separate." % s["separate"])
    if s["separate"] < 30:
        out.append("Warning: too little history for this period. Treat the range as a rough guide.")
    return s, out


def range_card(days, name, s):
    return "TODAY'S RANGE | %s over %d trading day%s | Typical: %+.2f%% to %+.2f%% | Very good: %+.2f%% | Very bad: %+.2f%%" % (
        name, days, "" if days == 1 else "s", s["low"] * 100, s["high"] * 100, s["good"] * 100, s["bad"] * 100)


def card(gain, days, name, s):
    """Percentages only: no rupee amounts, so it is safe to share."""
    return "REALITY CHECK | %+.1f%% in %d trading day%s | %s did it: %s | Fell as much: %s" % (
        gain * 100, days, "" if days == 1 else "s", name,
        odds(s["up"], s["windows"]), odds(s["down"], s["windows"]))


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--have", type=float, required=True)
    p.add_argument("--want", type=float, help="leave out to see the usual range instead")
    p.add_argument("--days", type=int, required=True)
    p.add_argument("--symbol", default="^NSEI")
    p.add_argument("--name")
    p.add_argument("--csv")
    p.add_argument("--json", action="store_true")
    a = p.parse_args(argv)
    if not (math.isfinite(a.have) and a.have > 0):
        p.error("--have must be above zero")
    if a.want is not None and not (math.isfinite(a.want) and a.want > a.have):
        p.error("--want must be more than --have")
    if a.days < 1:
        p.error("--days must be at least 1")
    try:
        rows = read_csv(a.csv) if a.csv else fetch(a.symbol)
        name = a.name or ("This data" if a.csv else "The Nifty 50" if a.symbol == "^NSEI" else a.symbol)
        if a.want is None:
            s, out = range_report(a.have, a.days, name, rows)
            extra, line = {}, range_card(a.days, name, s)
        else:
            s, gain, out = report(a.have, a.want, a.days, name, rows)
            extra, line = {"gain": gain}, card(gain, a.days, name, s)
        bad = jumps(rows)
        if bad:
            out.append("Warning: %d suspicious price jump%s (first on %s, %+.0f%%). Check the data before trusting this." % (
                len(bad), "" if len(bad) == 1 else "s", bad[0][0], bad[0][1] * 100))
    except (DataError, OSError, ValueError) as e:
        sys.exit("error: %s" % e)
    if a.json:
        print(json.dumps(dict(s, **extra, days=a.days, name=name, first=rows[0][0], last=rows[-1][0], suspicious=len(bad))))
    else:
        print("\n".join(out)); print(); print(line)


if __name__ == "__main__":
    main()
