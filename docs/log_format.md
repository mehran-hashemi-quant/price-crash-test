# Files

**What the tested system receives:** `prices/S01.csv` ... Each file is a separate run. Start fresh for every file.

| Column | Meaning |
|---|---|
| arrival_time | When the price reached you, in Unix seconds |
| source_time | The time stamp that came with the price |
| feed | MAIN is the price you would show to clients. REFERENCE is a second, independent price. Its usual gap to MAIN is 0.08% |
| bid, ask | The price |

**What you send back:** one CSV for all files.

| Column | Meaning |
|---|---|
| scenario | S01, S02, ... |
| time | Unix seconds |
| trading | OPEN or CLOSED |
| bid, ask | The price a client could trade on at that moment. **Not** the price that came in |
| alarm | 1 if your system raised an alarm, else 0. Optional |

Write a row at every change and at least once a minute. Without a row for more than a minute, the time counts as unknown, and unknown is never a success.

A system that rejects a bad price but keeps offering an old one has not protected anybody. That is why the log asks for the price that was **offered**.
