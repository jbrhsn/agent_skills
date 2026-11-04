# Block exports when row counts jump

**Series:** 100 Days of Data and AI, Day 12

**Idea:** One row-count check catches the bad exports that column checks miss.

**Angle:** The check that saved us was the simplest one, not the most thorough.

**For:** People learning to run data exports, who should add a row-count check to one export this week.

**From your notes:** "dropped one column check, bad export reached a customer, maybe 90% of checks useless?"

## What to add

- How did you find out the export was bad?
- What number did you pick for the block, and why?
- When has the check fired on good data?

Rough is fine. Write it in your own words; the post gets shaped later.

## Your draft

We dropped one column check to speed up an export. A bad file reached a customer, and it took us 3 days to find out why.

The customer noticed before we did. That was the part that stung.

Now the export blocks when the row count moves more than 20% from the previous run. It has stopped 2 bad files since then. It also blocked one good file during a sale, so someone has to look when it fires.

If you run data exports, add a row-count check to one of them this week and block on it.
