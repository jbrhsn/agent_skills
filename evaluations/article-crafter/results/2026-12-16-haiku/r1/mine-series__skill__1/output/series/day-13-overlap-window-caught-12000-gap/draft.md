# A 48-hour overlap window caught a $12,000 gap in late rows

**Series:** 100 Days of Data and AI, Day 13

**Idea:** A 48-hour overlap window on late rows caught a $12,000 gap that the load had missed.

**Angle:** The take is that re-reading a 48-hour overlap on every run finds late rows that a single pass would leave behind.

**For:** Data engineers loading late-arriving rows into a warehouse, who should re-check a recent window on every run afterwards.

**From your notes:** "late rows: 48h overlap window caught the $12,000 gap"

## What to add

- How did you choose 48 hours, and how late do your rows usually arrive?
- What was the $12,000 gap: which table was it in, and how long had it gone unnoticed?
- When did you first notice something was off, and what did you check first?
- What does the overlap cost each run in time or compute?

Rough is fine. Write it in your own words; the post gets shaped later.

## Your draft
