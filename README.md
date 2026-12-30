![Price Crash Test: a gold bar on a test sled hits a glass barrier. The alarm rang. Did the protection hold?](cover.jpg)

# Price Crash Test

**A broker's price filter can ring the alarm and still let the wrong price in. This tool finds out, before a client does.**

It is not another filter. It is the crash test: hidden faults go in, a report card comes out. It asks four questions.

| | |
|---|---|
| **Noticed?** | Did an alarm ring within a minute? |
| **Held?** | Was the wrong price kept away from clients, for as long as it was wrong? |
| **Reopened?** | When the right price came back, was it let in? |
| **Left alone?** | Did a real crash stay tradable? |

![The report: two example systems, the same faults, very different results](images/report.png)

Two small example systems, the same 17 price files. System A noticed 8 of 13 faults and held **1**. System B noticed 10 and held **10**.
Both are teaching examples of mine, and I knew the fault list when I wrote them. They copy no product.

## How it works

```mermaid
flowchart LR
    P[Make a test pack<br>17 numbered price files] --> S[Tested system<br>plays them in its<br>test environment]
    P -. sealed with SHA-256 .-> K[Answer key<br>stays with you]
    S --> L[One log: open or closed,<br>and at what price]
    L --> R[Report card]
    K --> R
```

No connection to anything live, no settings to share, no client data. The log asks for the price a client **could trade on**, not for "accepted" or "rejected".
A system that rejects a bad price but keeps offering an old one has protected nobody. A missing log line counts as unknown, never as a success.

```bash
python -m crashtest.pack demo --seed 7
cd example_systems
python system_a.py ../demo/prices ../System_A.csv
python system_b.py ../demo/prices ../System_B.csv
cd ..
python -m crashtest.score demo System_A.csv System_B.csv --out report
```

```text
System_A: noticed 8/13, protected 1/13, reopened 4/13, left healthy markets alone 3/4
System_B: noticed 10/13, protected 10/13, reopened 13/13, left healthy markets alone 3/4
```

Python 3.10 or newer, nothing to install. [The two file formats](docs/log_format.md) · [Where the faults come from](docs/cases.md)

## Why I built it

I had tested seven simple price checks, and three of them together, on real gold prices with simulated faults. Rules, thresholds and seven predictions were locked before the
reference prices of the test period were downloaded. The test ran once, on 65 days. **All seven predictions held.** This is the one I keep thinking about:

![The check learned the wrong price, then it blocked the right one: a fake bar inside, the real gold bar outside a locked gate](images/the_wrong_one_is_inside.jpg)

![One hour of a wrong price: checks that learn leave it open for 30 minutes, then block the right price for 30 minutes](images/one_hour.png)

Checks that get used to a new level stop the wrong price at first. Trading is reopened, and now the wrong level is the normal one. When the right price returns, **it** looks wrong.

![Alarm against protection for eight checks](images/alarm_or_protection.png)

- **A jump limit with confirmation** rang in 100% of the five jump faults and held none of them. The wrong price stayed steady, so it was confirmed.
- **An error that is already old** was held in at most 14% of the cases by the checks that learn, and in 83% by a plain comparison with a second price.
- **Late prices** were held by no check.

![Which check holds which fault](images/matrix.png)

The plain comparison has its price too. It held only 63% of the small 0.33% errors, and it stopped the right price 0.081% of the time, close to my limit of 0.1%.
Most of that, 91%, fell on two days in October when the usual gap between the two markets had grown. Something that never learns has to be updated by a person.

<details>
<summary><b>How the locked test was done</b></summary>

- **Prices:** gold perpetuals of two exchanges, one value per second. One plays the broker's price, the other the second source.
- **Choosing thresholds:** 65 days, March to July 2026. Highest share of faults held, with at most 0.1% of the right price stopped.
- **Test:** 65 days, 3 August to 30 October 2026. This is a partly unseen test, not a blind one: I had seen one of the two price series in earlier work.
- **Faults:** 12 shapes at 200 random times, scored for ten minutes, then a one-hour version at 100 times. Held means at least 90% of the wrong seconds were kept out.
- **Reopening after 30 minutes** without a look at a second source is my assumption. With 5 minutes, the wrong price is open for 54.9 minutes and the right one blocked for 5.1.
- **Changes before the lock** are listed in the [plan](research/PLAN_v1.md). Nothing was changed after it. The locked files are in [`research/`](research) with their SHA-256 list.

</details>

## Check it yourself

```bash
pip install -r requirements.txt
python tools/check.py            # recounts the numbers on this page, compares the locked files with their hashes
python -m pytest -q tests        # 10 tests, for example: always closed is not a good grade
```

| Folder | Content |
|---|---|
| `crashtest/` | The tool: make a pack, score a log, write the report |
| `example_systems/` | Two small protections to try it on |
| `example_report/` | The report above. Download it and open it in a browser |
| `research/` | The locked study: plan, code, predictions, results |
| `docs/` | File formats and the source of the faults |

## Limits

- **No commercial system has been tested.** Nothing here says how good any vendor or broker is.
- The faults are simulated. Most shapes come from published decisions of the UK Financial Ombudsman Service, which say nothing about how often such errors happen.
- The study used trade prices of gold perpetuals, not the bid and ask of a CFD broker. The pack uses synthetic prices, one instrument, one-second steps.
- Testing trading systems with bad data is an established craft at exchanges. This is a small, open version for one question.
- A report is not a certificate.

**Do you run a price filter or a bridge?** I would like to know one thing: could you play such a file in your test environment and export the price clients could trade on? Open an issue or write to me.

## Licence

Code: MIT. The results in `research/out/` are CC BY-NC-SA 4.0, because one of the two price sources is. [Details and credits](LICENSE-DATA.md)

Not financial advice.

**Mehran Hashemi** · [more projects](https://github.com/mehran-hashemi-quant) · [LinkedIn](https://www.linkedin.com/in/mehran-hashemi-algo)
