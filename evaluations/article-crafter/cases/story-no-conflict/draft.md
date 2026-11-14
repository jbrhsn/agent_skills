# Our move to the new scheduler

This is for data engineers planning a move to a new job scheduler. Plan the move in waves, not all at once.

In April we moved our 140 nightly jobs from cron to the new scheduler. We did it in four waves of 35 jobs, one wave a week, starting with the jobs nobody reads in the morning.

Every wave went as planned. After the fourth week all 140 jobs ran on the new scheduler, and failed-job alerts now reach the owning team within 5 minutes instead of the next morning.

If you plan the same move, start with the jobs nobody reads in the morning.
