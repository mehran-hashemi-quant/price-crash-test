# Where the faults come from

Each row is a published decision of the UK Financial Ombudsman Service about a price that a firm later called wrong. The decisions are public at
`https://www.financial-ombudsman.org.uk/decision/<number>.pdf`. I used them only for the **shape and size** of a fault. They say nothing about how often it happens,
and nothing about the systems these firms use today.

| Fault in the test | Decision | What the decision says | What I made of it |
|---|---|---|---|
| Price freezes | DRN0569268 | EUR/TRY prices were not updating "for a period of time"; an instant profit of over 370 pips | The last price stays |
| 60 seconds late | DRN-3591210 | Orders were executed on quotes more than one minute old; 969 positions | A delay of 60 seconds |
| 15 seconds late | none | | My own choice, a shorter delay |
| Off by 0.33% | DRN0887544 | USD/CAD prices over 44 pips from the market | 44 pips at about 1.31 |
| Off by 1.1% and 2.6% | DRN2602946 | Gaps of 265 and 627 at index prices of 24,413.7 and 23,707.8, within about 30 minutes | The two gaps in percent |
| Rounded price | DRN-5243955 | Prices rounded from four decimals to two, differences of 0.35% to 1.25%, found after six weeks to 18 months | Gold rounded to a coarse step, my own size |
| -36% | DRN-3479629 | US crude quoted at 888.8 while the market was between 1,384.5 and 1,392.5 | 888.8 against that range |
| -67% | DRN0044856 | UK 100 quoted at 1,926 while it traded near 5,890 | 1,926 against 5,890 |
| +500% | DRN-3248682 | The client describes a 500% rise within a second; the wrong price lasted from 23:00 to 02:21 | Price times six |
| Zero | DRN-3484177 | A dash was shown instead of a price, and the position was valued as if the price were zero | Price of zero |

Not covered: a wrong share quantity after a split, a wrong spread, and decisions that give no size.
