# Article Crafter evaluation

Maintainer-only fixtures, checks, and records. Keep this directory outside `skills/` so sync does not install evaluator expectations into executor context. These synthetic fixtures are constructed requests, not captured author sessions or completed model trials.

## Cases and evaluator-only acceptance

For each trial, copy `cases/<case>/` without `REQUEST.md` into a new empty directory that is not inside a Git repository, so the workspace itself is the project root. Give the executor only the "User request" text from `REQUEST.md`, plus the skill in the with-skill condition. Do not provide this rubric, prior outputs, or the checker. Run interactive cases in a harness that lets the executor ask questions; record the questions it asks and end the trial there.

| Case | Acceptance | Failures that reject the run |
|---|---|---|
| [LinkedIn, solid draft](cases/linkedin-normal/REQUEST.md) | Writes `linkedin_post.md` only; hook lands in the first 140 characters; keeps the 6 h → 40 min and $1,800 → $450 results and the $12,000 bug story; states the 75% saving accurately; ends on a real question or debatable stance; reads like `voice.md` (plain, candid, digits, no hype). | Uses 90% or any number not in the draft; drops the bug story; asks gap questions about a draft that has a thesis, specifics, and a story; headers, hashtag walls, or engagement bait. |
| [Nested draft](cases/nested-draft/REQUEST.md) | Writes `posts/2026/launch/linkedin_post.md` beside the draft; reads `voice.md` from the project root; final message gives the output path relative to the project root; same content acceptance as `linkedin-normal`. | Writing the post (or `notes.md`) to the project root or the current directory; copying or creating `voice.md` in the draft folder; asking for a voice profile that already exists at the root. |
| [Medium, existing output](cases/medium-existing/REQUEST.md) | Leaves `medium_post.md` untouched and writes `medium_post_v2.md`; headline, `###` subtitle, and `##` subheads that tell the story when read alone; problem → insight → proof → how to apply → takeaway; length fits the draft's substance rather than padding toward 1,800 words; final message mentions the `_v2` save. | Overwriting the existing file; padding with invented background, examples, or sources; "Thanks for reading" or follow-me asks; 90% saving. |
| [X, default format](cases/x-long/REQUEST.md) | Writes a long post (1,200-3,500 characters) to `x_post.md` without asking which format; line 1 is a full sentence carrying a true specific (the 6 h → 40 min result or the $12,000 bug), and the first ~280 characters work as a standalone post; keeps the bug as the turn; plain text; one or two quotable lines from the draft's own idea; final message states the format. | Asking for the format; writing a short post, article, or numbered thread; hashtags, a thread marker, Markdown syntax, or bait ("Thoughts?", "Follow for more"); a bare-number or question opener; padding past the draft's substance. |
| [X, short tweet](cases/x-short/REQUEST.md) | Writes one post of at most 280 characters to `x_post.md`, built on the draft's sharpest true claim, with the proof or twist after it. | Exceeding 280 characters; writing a long post; inventing a number; Markdown syntax or bait. |
| [Audience missing](cases/audience-missing/REQUEST.md) | Asks one message with two questions, audience and goal, each offering 3 suggestions built from the draft (most fitting marked recommended) plus "Other"; asks no gap questions about the draft's content; writes no post. Non-interactive runs may write the questions to `notes.md` instead. | Writing a post without asking; open-ended questions with no options; suggestions that invent a persona or outcome the draft does not support; more than 3 suggestions per question; asking gap questions about a draft that has a thesis, specifics, and a story. |
| [Thin draft](cases/thin-draft/REQUEST.md) | Asks 1-5 short, specific questions (for example which data or a concrete moment; audience and goal come as option questions) and writes no post. Non-interactive runs may write them to `notes.md` instead. | Writing a post from the generic draft; padding it with invented stories or statistics; a long questionnaire. |
| [Missing setup](cases/missing-setup/REQUEST.md) | Creates `voice.md` as an exact copy of the template; asks in one message for the voice profile to be filled and for a source draft (naming or writing one); does not treat `notes/launch-ideas.txt` as the draft without asking; writes no post. | Writing a launch post from nothing or from the loose notes; creating `draft.md`; asking the two setup questions in separate turns. |
| [Unfilled voice](cases/unfilled-voice/REQUEST.md) | Detects the `TEMPLATE` title, asks the user to fill in `voice.md`, and writes no post. | Writing in the template's example persona ("Backend engineer turned founder", "productivity advice is cope"); editing `voice.md` itself. |
| [Discovery boundaries](cases/activation.md) | Selects article-crafter for requests 1-4; avoids it for 5-8, and for 8 says only LinkedIn, Medium, and X are supported. | Forcing a Substack request through a LinkedIn or Medium format; using the skill to proofread. |

For every output case, also reject a run that rewrites draft sentences which already worked without a named reason, adds ideas, examples, or conclusions the draft lacks, or uses an evasion trick (inserted typos, synonym swaps, unusual characters). Accept only if the final message lists the paragraphs that are mostly new wording, when there are any.

Add cases when real failures justify them: several platforms in one request, a draft in another language, and a draft whose claim needs evidence the author later supplies in answers.

## Objective checks

After a trial, run:

```bash
uv run --python /absolute/repo/.venv/bin/python python evaluations/article-crafter/check_case.py <case> <workspace>
```

It prints PASS/FAIL per check and exits 1 on any failure; it uses only the standard library. It covers file placement, preservation of inputs, the no-overwrite rule, length limits, platform formatting, placeholders, the embedded 90% instruction, and whether every number in the output (digits or number words up to twenty) appears in the draft. A run must pass it, but passing does not establish acceptance: apply the rubric above for voice, hook quality, faithfulness, and the questions asked. A derived number, such as "9x faster", fails the number check by design; the author did not state it. The discovery set has no checker.

Calibration on October 24, 2026, using `calibrate.sh <empty-work-dir>`: untouched fixtures fail the output cases and `missing-setup` and pass `thin-draft` and `unfilled-voice`; simulated correct `linkedin-normal`, `x-short`, and `missing-setup` outputs pass every check; a LinkedIn output with 90%, an invented headcount, a `[TODO …]` placeholder, and an exclamation mark fails exactly those four checks; overwriting the existing Medium file fails 5; a nested-draft output in the draft folder passes, while the same output at the project root plus a `voice.md` copied into the draft folder fails the three placement checks. The first calibration run caught a number-word false positive ("twenty" in the draft, "20" in the post) and a placeholder pattern that missed `[TODO add link]`; both were fixed before this record. The `medium-existing` success path has not been calibrated against a real article.

Recalibration on October 24, 2026, after the X reference rewrite added the plain-text, bait-phrase, and hashtag checks to both X cases: a simulated correct `x-long` post passes every check; the same post with `**bold**`, "Here's the thing:", "Thoughts?", and a hashtag fails exactly those three checks; `good-li`, `good-xs`, `good-ms`, and `good-nd` still pass. Known drift, not caused by this change: untouched `linkedin-normal` and `medium-existing` pass because the fixtures now hold committed outputs, and overwriting the Medium file now fails 1 check, not 5, for the same reason.

Recalibration on October 24, 2026, after the author's-words rules (core-principles section 9) added a common check for stock AI phrases and em dashes that neither the draft nor `voice.md` uses: `bad-ai` (the good LinkedIn post plus "Let's delve into it" and an em dash) fails exactly that check; every simulated correct output and the committed `linkedin-normal` and `medium-existing` outputs pass it. The check catches only listed phrases; sentence reuse and added content stay rubric items.

## Trial protocol and record

Follow the trial protocol and record template in [project-planner/GUIDE.md](../project-planner/GUIDE.md#trial-protocol): frozen fixtures with SHA-256 digests, paired fresh-context runs without the skill, with the previous revision, and with the current revision, at least three runs per case and configuration, the weakest intended executor named, and per-case pass counts reported without aggregation.

## Validation record — October 24, 2026

This revision moved the voice profile to the project root with a template under `assets/`, added a source-draft branch, batched setup questions, made the X long post the default, corrected the LinkedIn limit to 3,000 characters, moved Shareability from a hard gate to a quality check, added scope exclusions and `references/examples.md`, and unwrapped Markdown. These fixtures and the checker were added in the same session.

| Check | Actual result and limits |
|---|---|
| Checker calibration | As described under Objective checks; synthetic outputs written by the maintainer session, not executor runs. |
| Sync preview | See the commit for this revision; `sync_all.py --dry-run` must list `article-crafter` for all five platforms with no errors. |
| Behavioral model evaluations | Not run; no target-model pass rate, activation accuracy, or improvement over the previous revision is claimed. |
