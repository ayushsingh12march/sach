---
name: reality-check
description: Answers "how much can I make from this money today?" with the usual range, good and bad, and "is my target realistic?" with how often the Nifty or an Indian stock really did it. Use for money goals or amounts with a time, such as "what can 30,000 become today", "how much can I earn from 50,000 in a month", "turn 30,000 into 33,000 today", "double my money in a year", "30 hazaar ko 33 hazaar banana hai", or "aaj kitna kama sakta hoon".
---

# Reality Check

Answers with history, not opinion. Read-only: never place, suggest or size a trade here.

1. Get the amount and the time. If they name a target, use it. If they ask "how much can I make", leave out `--want` to get the range.
2. Turn the deadline into trading days: today or tomorrow = 1, a week = 5, a month = 21, a year = 250.
3. Run it from this skill's folder. For a named stock add `--symbol RELIANCE.NS` (NSE) or `.BO` (BSE).

       python3 scripts/reality.py --have 30000 --want 33000 --days 1    # a target
       python3 scripts/reality.py --have 30000 --days 1                 # the usual range

4. If prices cannot be fetched, say so and ask for a CSV with `date,close` (`--csv file.csv`). Never fill in numbers from memory.

## Replying
- Reply in the user's language (English, Hindi or Hinglish). Do not change any number.
- Target: verdict first, then how often it happened, how often it fell as much, and the realistic time.
- Range: say first that nobody can know today's result. Always give the bad days next to the good ones. Never quote only the best case or a single expected amount.
- Always give the count and the dates. Pass on every Note and Warning.
- Say it is past data, not a forecast. "Never" means never in this data, not impossible.
- Be kind. If they need the money for a bill or debt, help with that instead of the target.
- Offer the last line of the output as a share card. It has no rupee amounts; do not add any.
- If they ask how to reach the target anyway, do not suggest leverage, options or a stock pick.
