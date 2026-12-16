# article-crafter on Haiku: trials and revisions, December 16, 2026

Branch `test/article-crafter-haiku-trials`, from `main` at `7282d75`. Executors were Claude Code general-purpose subagents with the model alias `haiku`, each with a copy of a case folder (without `REQUEST.md`), a frozen copy of the skill, and the user request.

## Result

| | Before revision (round 1) | After revision (rounds 2-5) |
|---|---|---|
| Cases passing, of 36 | 20 | 33 |
| Provisional | 1 | 1 (`nested-draft`) |
| Unstable | - | 1 (`linkedin-normal`, 2 of 4 runs passed) |
| Failing | 15 | 1 (`medium-news`) |
| Longest LinkedIn line, words | 24-74 | 15-20 |

The "after" column takes each case's latest runs. **Not every case ran on the final skill text:** 15 cases ran on it (round 5), and the rest ran on the round 2, 3, or 4 text, before later small edits. Most cases have one run.

## What was wrong and what changed

| Failure seen on Haiku | Change | After |
|---|---|---|
| Draft paragraphs pasted into LinkedIn posts as single lines, up to 74 words | Layout rule in `linkedin.md` Step 6, plus `scripts/check_output.py` | 20 words or fewer in every post written |
| Idea scaffolds of 167-199 words against a 150 cap | Per-field limits in `idea-mining.md`, same script | All scaffolds pass |
| "Make it more shareable" stopped after the review | `SKILL.md` and `virality.md`: Review, then Improve, in one turn | Rewrite produced in 5 of 5 runs; 4 paused first to ask a question the draft could not answer, which the skill requires |
| One story split into two ideas | `idea-mining.md`: one event gives one idea | 3 folders, as expected |
| Invented or derived figures ("Two checks", "about 62 months") | Rule in `SKILL.md`: no new counts, totals, or ratios | Not seen again |
| Multi-platform post dropped the headline results | `linkedin.md` Step 5: results always stay | Kept in 3 of 3 runs |
| A story about a team change labelled Project showcase | `linkedin.md` Step 1: Thing versus Story | Not seen again, but see `linkedin-normal` below |
| Story with no conflict written instead of queried (round 2 only) | `SKILL.md` step 5: that story is thin, so ask | Asked in 3 of 3 runs |
| One-change draft given 3 X posts | `x.md`: problem, change, and result are one angle | 2 posts in 3 of 3 runs |
| X hooks over 12 words | Script also checks X hooks | Not seen again |
| Quality-control file skipped; image-offer line and per-archetype caveats missing | `SKILL.md`: read the file with the reading tool; ordered final-message template | Much better, not solved (below) |
| Rewritten Medium article repeated sentences | `virality.md` Improve step 4 | Clean in 2 of 2 runs |

## Still open

- **LinkedIn archetype choice is unstable** for a draft that is both an incident and an argument: `linkedin-normal` got the near-miss archetype three times and community provocation once, which the rubric rejects. One near-miss run also left a sentence pointing at nothing ("In week two we found it.").
- **The image-offer line is still sometimes missing** from the final reply (`medium-news` in round 5, one multi-platform and one X run in round 2).
- **Checks get skipped after a question.** Runs that resumed after asking for audience and goal often did not open `quality-control.md` and said so.
- One multi-platform run wrote a fourth X post that overlaps another's angle.
- One `linkedin-images` post put a blank line after every sentence.

## Baseline without the skill (round 1, 8 cases)

Haiku alone kept a "Comment INTERESTED" bait line and left a date placeholder, added hashtags, wrote a numbered thread for X, filled a thin draft with a writing sample from `voice.md`, and reviewed a post without writing a report. The skill prevented each of these.

## How far to trust this

- Graded by the agent that wrote the revisions, against the rubrics in `../../GUIDE.md`, using `check_case.py`, the final replies, and the outputs. Rubric items were not re-read line by line for every passing round 5 case.
- This is not the full `../../../TRIAL_PROTOCOL.md`: mostly one run per case, and subagents inherit this repository's instructions instead of starting clean.
- Haiku only. No larger model was run against the revised skill.
- Skill selection was a simulation: one Haiku subagent judged 28 requests and all 28 matched. The description did not change.
- The checks for the three new cases (`review-medium`, `medium-incident`, `multi-platform`) have no simulated correct output in `calibrate.sh`. All 27 existing simulated outputs still pass.
- The number check reads "one" as a figure, so one `x-one-angle` run is flagged for "one change". It was graded a pass.
- Where the skill asked a question with no scripted reply, the runner sent the recommended option or "apply the rest".

## Layout

`r1` to `r5` hold one folder per trial with `output/`, `transcript.md`, and `check.txt`, plus `manifest.json` and `summary.json` per round. `r1/GRADES.md` has the round 1 grades and `discovery.md` the selection check. To run a round: `uv run --python .venv/bin/python python evaluations/article-crafter/trials.py setup <run> <round> <work-dir> <case>[*N]`, start one executor per prompt file, then `trials.py collect <run> <round> <work-dir>`.
