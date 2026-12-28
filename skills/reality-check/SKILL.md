---
name: reality-check
description: Shows how often the Nifty or an Indian stock has actually made the gain someone wants in the time they have, and how often it fell as much. Use for money goals with a deadline, such as "turn 30,000 into 33,000 today", "double my money in a year", "can I make 5% this week", "30 hazaar ko 33 hazaar banana hai", or "is my target realistic".
---

# Reality Check

Answers "is this target realistic?" with history, not opinion. Read-only: never place, suggest or size a trade here.

1. Get three things: amount now, target, deadline. Ask only for what is missing.
2. Turn the deadline into trading days: today or tomorrow = 1, a week = 5, a month = 21, a year = 250.
3. Run it from this skill's folder. For a named stock add `--symbol RELIANCE.NS` (NSE) or `.BO` (BSE).

       python3 scripts/reality.py --have 30000 --want 33000 --days 1

4. If prices cannot be fetched, say so and ask for a CSV with `date,close` (`--csv file.csv`). Never fill in numbers from memory.

## Replying
- Reply in the user's language (English, Hindi or Hinglish). Do not change any number.
- First line: the verdict. Then how often it happened, how often it fell as much, and the realistic time.
- Always give the count and the dates. Pass on every Note and Warning.
- Say it is past data, not a forecast. "Never" means never in this data, not impossible.
- Be kind. If they need the money for a bill or debt, help with that instead of the target.
- Offer the REALITY CHECK line as a share card. It has no rupee amounts; do not add any.
- If they ask how to reach the target anyway, do not suggest leverage, options or a stock pick.
