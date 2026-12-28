<p align="center"><img src="assets/hero.svg" alt="Sach: Can 30,000 become 33,000 today? Extremely rare: 1 of 4,727 trading days." width="820"></p>

<h1 align="center">Sach (सच)</h1>
<p align="center"><b>Everyone sells you stock tips. This tells you the truth.</b><br>
An honest money co-pilot for Indian investors, inside Claude.</p>
<p align="center">
<a href="https://github.com/ayushsingh12march/sach/actions/workflows/tests.yml"><img src="https://github.com/ayushsingh12march/sach/actions/workflows/tests.yml/badge.svg" alt="tests"></a>
<img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT licence">
<img src="https://img.shields.io/badge/python-3.9%2B%2C%20no%20dependencies-blue" alt="Python 3.9+, no dependencies">
</p>

## "How much can I make from ₹30,000 today?"

Everyone asks. Few people answer honestly. Sach does:

| Kind of day | ₹30,000 changes by |
|---|---|
| 🟢 Very good (best 1 in 20) | **+₹559** or better |
| ⚪ Typical (middle half) | **-₹157 to +₹195** |
| 🔴 Very bad (worst 1 in 20) | **-₹546** or worse |

<sub>If it moved like the Nifty 50 did on 4,727 trading days, 2007 to 2026. Past results, not a forecast. Before costs and tax.</sub>

Any amount. Any period. The Nifty 50, or a stock you name.

## We tested 5 famous trading techniques. Holding won 74 of 75 times.

15 big Indian stocks, 2011 to 2026, after costs:

| Technique | Typical return a year | Beat just holding |
|---|---|---|
| **Just holding** | **12.0%** | |
| Golden cross (50/200-day) | 6.0% | 1 of 15 |
| 12-month momentum | 5.6% | 0 of 15 |
| Above 200-day average | 4.2% | 0 of 15 |
| 55-day breakout | 2.4% | 0 of 15 |
| RSI dip (buy below 30) | 0.9% | 0 of 15 |

**The likely reason:** these rules spend a lot of time out of the market, pay costs on every trade, and often miss the rebound. Many did soften the worst fall, which matters to some people.

**Be fair to them:** these are today's large companies, which flatters holding. Idle cash earns nothing here. One fixed setting was tested for each rule.

Check it yourself: `python3 skills/stock-study/scripts/study.py test RELIANCE.NS TCS.NS`

## Then we tested buying the strongest stocks. It won, but not by enough to trust.

Every month, own the 10 best performers of the past year (skipping the latest month). 44 large companies of about 2010, **including ones that later collapsed**, 2011 to 2026, after costs:

| | Return a year | Worst fall |
|---|---|---|
| **Strongest 10, swapped monthly** | **13.5%** | -42% |
| Owning all 44 equally | 12.1% | -55% |

**Why we don't call it proven:**
- **It faded.** It was ahead by 2.7% a year in the first half and behind by 0.1% in the second.
- **It depends on the setting.** We fixed 10 stocks before testing. Checked afterwards, 5 stocks made 9.2% and 15 made 15.4%.
- **Luck could explain it.** It beat 84% of random 10-stock picks. We'd want at least 95%.
- **Tax isn't included.** It replaces the whole portfolio about three times a year, so tax would take a real bite.

**Real funds that do this, after fees,** 12 March 2021 to 24 December 2026:

| Fund (direct, growth) | Return a year | Worst fall |
|---|---|---|
| UTI Nifty 200 Momentum 30 | 13.7% | **-31%** |
| Motilal Oswal Nifty 500 | 12.3% | -19% |
| UTI Nifty 50 | 10.4% | -17% |

More return, much bigger falls, and it trailed both plain funds in 2022, 2025 and 2026. These funds are examples, not recommendations.

<sub>The company list was rebuilt from memory, not from an official index. Six names had no price data: HDFC, IDFC, Jaiprakash Associates, Reliance Capital, Cairn India and Ranbaxy. That could move the result either way.</sub>

Check it yourself: `python3 skills/stock-study/scripts/rank.py stocks` and `rank.py funds`

## Use your own lists

Every test runs on a [plain list](skills/stock-study/lists) you can change. Tell Claude "make a list of my bank stocks and test it", or:

```bash
cd skills/stock-study/scripts
python3 lists.py new banks HDFCBANK ICICIBANK SBIN    # start a list
python3 lists.py add banks AXISBANK                   # change it any time
python3 study.py test --list banks                    # test it
python3 lists.py new mine --from big-2010             # or start from ours
```

Your lists stay on your computer and survive updates. Each has a date and a short id, so two people can tell if they tested the same thing. Testing only today's winners will make almost anything look good.

**Next proof:** a [30-day paper trial](PAPER_TRIAL.md) with the rules locked in advance. Results get posted, win or lose.

## The vision

**Connect your Kite. Ask anything. Get the truth. Stay in control.**

| | What you'll be able to ask | Status |
|---|---|---|
| 🎯 **Today's Range** | "What could ₹50,000 become this month?" | ✅ **Works now** |
| 🔍 **Reality Check** | "Can I double my money in a year?" | ✅ **Works now** |
| 📈 **Stock Study** | "What's the trend in TCS? Is it oversold?" using end-of-day prices | ✅ **Works now** |
| 🧪 **Technique Test** | "Does the golden cross really work on Reliance?" | ✅ **Works now** |
| 🏆 **Strongest Stocks Test** | "Does buying the best performers beat owning them all?" | ✅ **Works now** |
| 📋 **Your lists** | "Add Infosys to my IT list and test it again" | ✅ **Works now** |
| 📰 **News mood** | "What are people saying about this stock?" with sources, as context and not a signal | 🌱 Early version |
| 🔗 **Kite connection** | "What's really driving my portfolio?" with live prices from your own account | 🔨 Next |
| 🩺 **GTT Doctor** | "Could any of my GTTs sell at a loss?" | 🔨 Next |
| 🧾 **Asli P&L** | "Is this loss real, or a bonus that isn't showing yet?" | 🗓 Planned |
| ✋ **Order drafts** | "Prepare this order." Sach drafts it, **you approve it in Kite** | 🗓 Planned |
| 🤖 **Your rules, on autopilot** | "Invest ₹5,000 in an index fund every month," with your limits and a stop button | 🔭 Exploring, subject to SEBI rules |

**Today, Sach is read-only and can't place trades.** If that changes, nothing will trade without rules or approval from you.

## Install in Claude Code

```text
/plugin marketplace add ayushsingh12march/sach
/plugin install sach@sach
```

Then just ask, in English, Hindi or Hinglish:

- "How much can I make from ₹30,000 today?"
- "Study TCS for me"
- "Does RSI work on Infosys?"
- "Make a list of my bank stocks and test it"
- "Can I make 5% this week?"
- "Is doubling my money in a year realistic?"
- "Aaj 50,000 se kitna kama sakta hoon?"
- "30 hazaar ko 33 hazaar banana hai, ek mahine mein. Possible hai?"

No Claude? The script works on its own:

```bash
git clone https://github.com/ayushsingh12march/sach && cd sach
python3 skills/reality-check/scripts/reality.py --have 30000 --days 1                # the usual range
python3 skills/reality-check/scripts/reality.py --have 30000 --want 33000 --days 1   # a target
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
- **It can't trade today.** There is no order-placing code in this repo.
- **Your money stays private.** Your amounts aren't sent to the price source, and share cards show percentages only. What you type to Claude is covered by Claude's own privacy terms.

## Help shape it

Which feature should come first? [Open an issue](https://github.com/ayushsingh12march/sach/issues) and say why.

## Stats

Real numbers only, updated in [STATS.md](STATS.md), good or bad.

## Limits

- Uses daily closing prices, so it misses spikes within the day.
- Some of Yahoo's old prices are wrong (one shows Reliance up 337% in a day). Sach flags suspicious jumps, and technique tests start from 2010.
- Stock prices come from Yahoo Finance's public chart data and fund prices from mfapi.in. Either can be blocked or change. You can use your own file: `--csv prices.csv` with `date,close` columns.
- The Nifty 50 here excludes dividends. Costs and tax are not included.

**Not investment advice.** This is an educational tool. It isn't SEBI-registered, doesn't recommend any security and can't predict prices. Not affiliated with NSE, Yahoo, mfapi.in, any fund house or Anthropic.

---

If it saved you from one bad trade, **give it a ⭐** and send it to the friend who needs it.
