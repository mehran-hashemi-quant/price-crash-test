# Real Crash or Bad Price? Plan v1 (30 Dec 2026)
A benchmark of simple price checks. Not a new filter, not a copy of any product.

**Question.** Which simple checks stop trading on a wrong price, and how often do they stop trading when the price is right?

**Data.** Shown price: Binance XAUUSDT trades (CC BY-NC-SA 4.0). Reference: Hyperliquid xyz:GOLD trades, Hydromancer archive (CC BY 4.0). Prices only, no account column. One-second grid. Free, non-commercial, with attribution, derived results under the same licence.
Development: 65 weekdays, 11 Mar to 22 Jul 2026. Judge: weekdays 3 Aug to 30 Oct 2026, used once. This is a partly unseen test, not a blind one: the Binance prices of Aug to Oct were seen in earlier unrelated work; the Hyperliquid prices of Aug to Oct were never opened.
The daily break (20:55 to 22:05 UTC), Friday after 20:55 UTC, weekends and the first 30 minutes of a day are not scored.

**Failures.** Twelve shapes, sizes and delays from published complaint decisions (financial-ombudsman.org.uk; list in failures.py). They are simulated on real gold prices, not replays. Not covered: wrong quantity after a share split, wrong bid/ask spread, decisions without a published size. One extra row, a 3-second spike of 1.1%, is our own: it is the case the confirmation check is made for. It is shown separately and never used to choose thresholds.
Each shape is placed at the same 200 random times and scored for 600 seconds. A second is wrong when the shown price is more than 5 bp from the true one. A place with fewer than 30 wrong seconds is left out and counted.

**Checks.** jump limit; jump + confirmation; no-update timer; second feed; simplified two-stage example; lasting difference; plain gap (no learning); and timer + second feed + plain gap. Exact rules in checks.py. While a reference check is in alarm it does not learn the new level. A person looks and reopens after 30 minutes (assumption; 5 minutes is reported next to it). Reference older than 30 s = missing: alarm state stays as it was, and the missing share is reported.

**Measurement details.** Last traded price, held until the next trade; its age is counted from the original trade time. The age of the shown price is not reset by a repeated price. Random places may overlap in time; the number of different days is reported. In "rounded, for months" the rounding is present for 25 minutes before scoring, longer than any check remembers (11 minutes). "A person reopens" means: the level is accepted without looking at a second source.

**Scores.** Caught = at least 90% of the wrong seconds blocked. Alarm = any alarm within 60 s. Healthy stop = share of right-price seconds that are blocked, all time and in real shocks (5-minute move of 50 bp on the shown feed and 30 bp on the reference; 15 minutes from the start). Second measure: a one-hour fault at 100 places, then the right price for 30 minutes: minutes of wrong price that could be traded, and minutes of right price blocked afterwards.

**Thresholds.** Chosen on development only: highest average caught with healthy stop of at most 0.1%. Locked in chosen.json.

**Predictions.** Seven, with numbers, in predictions.py. A check may be called enough on its own only with at least 90% caught on average and at most 0.1% healthy stop. All seven are reported, whatever they show. No threshold, check or shape is changed after the judge run.

**Changes made after seeing development results (nothing was frozen yet).** (1) The first version let every check learn the wrong price after about 6 minutes: learning is now paused during an alarm. (2) The reopening time went from 5 to 30 minutes; both are reported. (3) The rule for a missing reference is now the same for all checks. (4) "Plain gap" was added because no other check saw the old rounding error. (5) A one-hour fault and the time after the fault were added after an outside review. Old versions are kept.

**What stops the project.** Reference present in less than 85% of the scored time. A check fails if healthy stop is above 0.1% on the judge months. Any result is published, including a win of the simplest check. Fewer than 10 real shocks: the shock column is descriptive only.

**What this can not say.** Minutes and percentages depend on the chosen fault length and reopening time, so both are shown at two values. Reopening after 5 minutes in a 10-minute fault fails partly by arithmetic. It is one instrument, perpetual-contract prices, trades and not quotes. It says nothing about a named broker or product, or about how often such errors happen.
