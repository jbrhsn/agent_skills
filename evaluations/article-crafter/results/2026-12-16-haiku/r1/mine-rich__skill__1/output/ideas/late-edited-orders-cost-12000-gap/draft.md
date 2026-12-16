# Late-edited orders cost us a $12,000 gap

**Idea:** Finance found a $12,000 gap because orders edited after midnight were skipped. A 48-hour overlap window fixed it, and the mistake still embarrasses the author.

**Angle:** The load skipped edits that landed just after its cutoff, and the fix was an overlap window that picks them up.

**Shapes:** story; before and after

**For:** a data engineer who loads orders on a daily cutoff, who should check how late edits are picked up before finance finds the gap.

**From your notes:** "finance found $12,000 gap, orders edited after midnight, we skipped them."

## What to add

- What was the exact cause of the gap, and how long did it take to find?
- Why 48 hours: how far back did the overlap window need to reach, and how did you choose that number?
- What happened the day finance found it, and who did you have to tell?
- What would you check differently now so the next cutoff does not drop edits?

Rough is fine. Write it in your own words; the post gets shaped later.

## Your draft
