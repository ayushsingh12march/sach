<p align="center"><img src="assets/hero.svg" alt="Sach: Can 30,000 become 33,000 today? Extremely rare: 1 of 4,727 trading days." width="820"></p>

<h1 align="center">Sach (सच)</h1>
<p align="center"><b>Everyone sells you stock tips. This tells you the truth.</b><br>
Claude skills for Indian investors. Read-only. No tips. No API key.</p>
<p align="center">
<a href="https://github.com/ayushsingh12march/sach/actions/workflows/tests.yml"><img src="https://github.com/ayushsingh12march/sach/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
<img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT licence">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20no%20dependencies-blue" alt="Python 3.9+, no dependencies">
</p>

> *"Can I turn ₹30,000 into ₹33,000 today?"*

A real question, put to an AI. It refused, and showed why. That answer was more useful than any tip, so it became a skill.

```text
Extremely rare.
You need +10.0% in 1 trading day.
The Nifty 50 reached that: <0.1% of the time (1 of 4,727).
The Nifty 50 fell that much: <0.1% of the time (2 of 4,727).
Best and worst result over 1 trading day: +17.7% / -13.0%.
At a steady 8-12% a year (not guaranteed) it takes about 10 months to 15 months.
Data: daily closes, 2007-09-17 to 2026-12-24. Past results, not a forecast. Costs and tax not included.
```

## Install in Claude Code

```text
/plugin marketplace add ayushsingh12march/sach
/plugin install sach@sach
```

Then just ask, in English, Hindi or Hinglish:

- "Can I make 5% this week?"
- "Is doubling my money in a year realistic?"
- "30 hazaar ko 33 hazaar banana hai, ek mahine mein. Possible hai?"

No Claude? The script works on its own:

```bash
git clone https://github.com/ayushsingh12march/sach && cd sach
python3 skills/reality-check/scripts/reality.py --have 30000 --want 33000 --days 1
```

## How realistic is your goal?

| Goal | Nifty 50 did it | Nifty 50 fell as much |
|---|---|---|
| +2% in a day | 4.2% of the time (197 of 4,727) | 4.2% of the time (200 of 4,727) |
| +5% in a day | 0.4% of the time (21 of 4,727) | 0.5% of the time (22 of 4,727) |
| +10% in a day | <0.1% of the time (1 of 4,727) | <0.1% of the time (2 of 4,727) |
| +5% in a week | 4.7% of the time (220 of 4,723) | 4.7% of the time (222 of 4,723) |
| +10% in a month | 5.8% of the time (272 of 4,707) | 5.3% of the time (251 of 4,707) |
| +20% in a year | 35.3% of the time (1,579 of 4,478) | 14.4% of the time (643 of 4,478) |
| Double your money in a year | 0.2% of the time (8 of 4,478) | can't fall 100% |

<sub>Daily closes, 2007-09-17 to 2026-12-24. "Did it" means any close within the period reached the goal. Longer periods overlap, so a year has only about 18 fully separate samples. Past results, not a forecast.</sub>

## Why trust it?

- **Every number comes from a tested script,** not from the AI's memory. Run it yourself and compare.
- **It shows the falls next to the gains.** Most people only show you one.
- **It can't trade.** There is no order-placing code in this repo.
- **Your money stays private.** Your amounts aren't sent to the price source, and share cards show percentages only. What you type to Claude is covered by Claude's own privacy terms.

## Roadmap

| Skill | What it tells you | Status |
|---|---|---|
| **Reality Check** | Is this goal realistic? | ✅ Ready |
| **GTT Doctor** | What will my GTT really do, and could it sell at a loss? | Next |
| **Asli P&L** | Is this loss real, or just a bonus or split not showing yet? | Planned |

Want one sooner? [Open an issue](https://github.com/ayushsingh12march/sach/issues) and say why.

## Stats

Real numbers only, updated in [STATS.md](STATS.md), good or bad.

## Limits

- Uses daily closing prices, so it misses spikes within the day.
- Prices come from Yahoo Finance's public chart data, which can be blocked or change. You can use your own file: `--csv prices.csv` with `date,close` columns.
- The Nifty 50 here excludes dividends. Costs and tax are not included.

**Not investment advice.** This is an educational tool. It isn't SEBI-registered, doesn't recommend any security and can't predict prices. Not affiliated with NSE, Yahoo or Anthropic.

---

If it saved you from one bad trade, **give it a ⭐** and send it to the friend who needs it.
