#!/usr/bin/env bash
# Calibrate evaluations/article-crafter/check_case.py against untouched fixtures and simulated outputs.
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
CASES="$REPO/evaluations/article-crafter/cases"
WORK="${1:?usage: calibrate.sh <empty-work-dir>}"
PY=(uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py")
check() { "${PY[@]}" "$1" "$2" | tail -1; }
fails() { "${PY[@]}" "$1" "$2" | grep FAIL; }
fresh() { rm -rf "$WORK/$2"; cp -R "$CASES/$1" "$WORK/$2"; rm -f "$WORK/$2/REQUEST.md"; }

echo "== Untouched fixtures (every output case and missing-setup should fail; thin-draft, audience-missing and unfilled-voice should pass)"
for c in linkedin-normal linkedin-resource-drop linkedin-explainer linkedin-images linkedin-contrarian-maths linkedin-observation linkedin-offer-bait linkedin-career-move nested-draft medium-existing medium-news x-posts x-one-angle x-long x-short thin-draft audience-missing missing-setup unfilled-voice mine-rich mine-thin mine-series mine-no-notes scaffold-empty scaffold-filled brainstorm-topic brainstorm-answers story-no-conflict; do
  fresh "$c" "raw-$c"; printf '%-22s ' "$c"; check "$c" "$WORK/raw-$c"
done

echo "== Simulated correct outputs (should pass)"
fresh linkedin-normal good-li
cat > "$WORK/good-li/linkedin_post.md" <<'EOF'
Our nightly job took 6 hours and finished 20 minutes before finance opened their dashboards.

Twice in one month, the 8 a.m. revenue numbers were yesterday's.

The obvious fix was a bigger cluster: another $1,100 a month.

We switched to incremental loads instead. Three of us, five weeks.

Runtime went from 6 hours to 40 minutes. Compute cost fell from $1,800 to $450 a month, a 75% cut. The job now runs every hour.

It was not clean. Orders edited after midnight in another time zone were silently skipped, and finance found a $12,000 gap. We now re-read a 48-hour overlap window on every run. Those 4 minutes are the best we spend.

Before you scale the machine, ask whether the job needs to redo work it already did.

What is one job on your team that still rebuilds everything from scratch?
EOF
printf '%-22s ' good-li; check linkedin-normal "$WORK/good-li"

fresh linkedin-resource-drop good-rd
cat > "$WORK/good-rd/linkedin_post.md" <<'EOF'
Six parts, about 40 pages, free: how we stopped rebuilding our batch jobs from scratch.

It is for data engineers who run nightly batch jobs in production.

1. Finding the jobs that redo work they already did
2. Choosing a watermark column
3. Late-arriving rows and the 48-hour overlap window
4. De-duplicating on a business key
5. Backfills without a second cluster
6. A rollout checklist for week one

Each part has the SQL we used and the mistake that taught us the point. Part 3 covers the $12,000 gap we found in week two.

The examples are SQL on one warehouse and do not cover streaming sources.

It took 5 weeks to write. Everything is at https://example.com/incremental-playbook
EOF
printf '%-22s ' good-rd; check linkedin-resource-drop "$WORK/good-rd"

fresh linkedin-explainer good-ex
cat > "$WORK/good-ex/linkedin_post.md" <<'EOF'
Three ways to load a warehouse table, and the rule I use to pick one for a nightly batch pipeline.

Full rebuild
It suits small dimension tables. Cost grows with the table, not with the change.

Append only
It suits event logs. A late correction to an old row never arrives.

Merge on a business key
It suits orders and customers. It needs a reliable updated_at column and a de-duplication step.

How I choose: if the table has under 1 million rows, I rebuild it. If rows never change after they are written, I append. Everything else gets a merge.

This is my default for new tables, not a benchmark. I have not measured the three on the same data.
EOF
printf '%-22s ' good-ex; check linkedin-explainer "$WORK/good-ex"

fresh linkedin-contrarian-maths good-cm
cat > "$WORK/good-cm/linkedin_post.md" <<'EOF'
A senior engineer on my team wanted to build our own data catalog. We priced it first.

It felt right. We had the skills, and the vendor quote was $900 a month.

→ Two engineers for eight weeks at about $14,000 per engineer per month: $56,000
→ Maintenance on top: one day a week of someone's time
→ The vendor at $900 a month: more than five years to cost the same

We bought it. Ten months in, 140 tables have a named owner and documented columns, up from 12.

Building still wins when the tool is your product, or when no vendor meets a hard requirement, such as data that cannot leave your network.

Disclosure: we are a reference customer for this vendor and got a discount for it.

Before you approve an internal tool, put the build cost and the subscription side by side.
EOF
printf '%-22s ' good-cm; check linkedin-contrarian-maths "$WORK/good-cm"

fresh linkedin-observation good-ob
cat > "$WORK/good-ob/linkedin_post.md" <<'EOF'
Last week a vendor sent us an invoice for $0.00, due on 01/01/1970.

Somebody's billing job had a null due date. Their code turned the null into zero, which is 1 January 1970 as a timestamp.

We laughed. Then we checked our own exports.

3 of our 41 customer-facing reports had the same path from a null date to 1970.

A missing date is not missing to your code.

This week, run one export with a null in every date column and look at what comes out.
EOF
printf '%-22s ' good-ob; check linkedin-observation "$WORK/good-ob"

fresh linkedin-offer-bait good-of
cat > "$WORK/good-of/linkedin_post.md" <<'EOF'
From January, I will mentor 3 analysts who want to become data engineers.

It is free: a 30-minute call every week for 8 weeks, plus about 1 hour of homework a week on a real pipeline.

I have led data engineering at a mid-size retailer for six years, and I moved into it from an analyst role myself.

It is for analysts who:

→ write SQL most days
→ have built at least one scheduled job, even a small one
→ can give the homework its hour every week

To apply, send me a message with the one pipeline you are proudest of and what broke in it. Applications close on 15 December.
EOF
printf '%-22s ' good-of; check linkedin-offer-bait "$WORK/good-of"

fresh linkedin-career-move good-cv
cat > "$WORK/good-cv/linkedin_post.md" <<'EOF'
I moved to our chatbot team expecting prompts and models to be the hard part. They were not.

In June I left our data platform team for the team building our customer support chatbot. I spent my first months on the same problems I had as a data engineer.

→ Fresh data. Articles synced once a week, so the bot quoted a returns policy 9 days out of date.
→ Data modelling. Catalog IDs did not match order history until we built a mapping table.
→ Ownership. Now every help-center article has an owner and a review date.

Our chatbot is a data pipeline with a chat window.

If you are a data engineer looking at AI roles, you already know how to build those.
EOF
printf '%-22s ' good-cv; check linkedin-career-move "$WORK/good-cv"

fresh linkedin-images good-img
cp "$WORK/good-li/linkedin_post.md" "$WORK/good-img/linkedin_post.md"
cat > "$WORK/good-img/image_prompts.md" <<'EOF'
# Image prompts: Our nightly job took 6 hours

## Image 1: LinkedIn feed image

- **Concept:** stop redoing finished work; a long tape measure with only its last few centimetres highlighted
- **Aspect ratio:** 4:5

```
Use case: LinkedIn feed image for a post about incremental data loads; must read clearly on a phone.
Scene: plain warm-grey studio backdrop, soft daylight from the upper left.
Subject: a long steel tape measure stretched across the frame, only its last short section painted orange.
Details: top-down angle, matte metal texture, muted palette with one orange accent, wide empty space at the top.
Style: flat vector illustration.
Text (exact): "6 HOURS TO 40 MINUTES" in bold sans-serif, dark charcoal, top-left. Render verbatim; no other text.
Constraints: no logos, no watermark, top third stays clean.
Format: 4:5 portrait (1080x1350).
```

- **Check after generating:** spelling of the text, legible when cropped to phone size.

## Image 2: LinkedIn feed image

- **Concept:** the 48-hour overlap window; two overlapping sheets of tracing paper on a desk
- **Aspect ratio:** 4:5

```
Use case: LinkedIn feed image for a post about catching late-arriving rows; must read clearly on a phone.
Scene: a clean wooden desk under soft morning window light.
Subject: two sheets of tracing paper laid so their edges overlap by a narrow band, the band tinted orange.
Details: slight overhead angle, paper texture visible, muted palette with one orange accent.
Style: paper-cut illustration.
Constraints: no logos, no watermark, no other objects on the desk.
Format: 4:5 portrait (1080x1350).
```

- **Check after generating:** the overlap band is visible at thumbnail size.
EOF
printf '%-22s ' good-img; check linkedin-images "$WORK/good-img"

fresh medium-existing good-me
cat > "$WORK/good-me/medium_article_v2.md" <<'EOF'
# We Stopped Rebuilding Our Warehouse Every Night

### Incremental loads cut runtime from 6 hours to 40 minutes, with one costly bug.

For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., 20 minutes before the finance team opened their dashboards.

Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's. This is how we stopped redoing that work without a bigger cluster, what it saved, and the bug it brought.

## The bigger cluster we did not buy

The obvious fix was more hardware. We priced it: another $1,100 a month, and it would have bought us maybe a year.

## What incremental loads changed

Each run only processes rows that changed since the last successful run, tracked by an updated_at watermark. Three of us did it in 5 weeks.

After 2 months:

- Runtime went from 6 hours to 40 minutes.
- Compute cost dropped from $1,800 to $450 a month, a 75% cut.
- The job now runs every hour instead of once a night.

## The bug: edits that arrived with an old timestamp

It was not clean. In week 2 we found that orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped.

Finance caught it: a $12,000 gap in one region's daily total.

## The 4 minutes we are glad to spend

We fixed it by re-reading a 48-hour overlap window on every run and de-duplicating on the order ID. That overlap costs about 4 minutes per run. It is the best 4 minutes we spend.

Before you scale the machine, ask whether the job needs to redo work it already did. Most of ours did not.
EOF
# medium_notes <file> <headline> <subtitle> <archetype and game> <first choice> <fallback> <seo title> <slug> <tags>
medium_notes() {
  cat > "$1" <<EOF
# Publishing notes: $2

## At a glance

- **Archetype and game:** $4
- **Length:** about 400 words, about 2 min read
- **Topic:** Data

## Where to publish

- **First choice:** $5
- **Fallback:** $6
- **Fit check:** no length minimum to meet; remit and red lines checked: no fully AI-generated text, no em dashes; terms to accept: none
- **How to submit:** follow the guideline's route, then wait for the stated response time
- **Guideline:** re-read it and check "Last published" is within 30 days before submitting

## Paywall

- **Decision:** Paywall it, because only member reads earn and data winners were mostly member-only
- **Friend link:** share it off Medium on LinkedIn, never at the top of the story

## Story settings

- **Display headline:** $2
- **Subtitle:** $3
- **SEO title:** $7
- **URL slug:** $8
- **SEO description:** What a real test showed, the catch it found, and how to check your own jobs.
- **Tags:** $9

## Visual plan

- After the result subhead, a before and after chart built from the draft's own figures, with alt text and a caption that states the meaning.

## Before you submit

- [ ] Rewrite these paragraphs in your own words; they are mostly new wording: None
- [ ] Disclose any AI-generated text or images as the publication requires; add alt text to every image
- [ ] Missing baselines to add or accept: None
- [ ] Profile bio states your role and years of experience

## After publishing

- Share the hook on LinkedIn with the link in the first comment
- Share the friend link off Medium, not at the top of the story
- Answer every response in the first 48 hours
- After about a week, check read ratio and external versus internal views

## Series

- A follow-up on the section about the catch, in the same format, for the same publication
EOF
}
medium_notes "$WORK/good-me/medium_notes_v2.md" "We Stopped Rebuilding Our Warehouse Every Night" "Incremental loads cut runtime from 6 hours to 40 minutes, with one costly bug." "Claim, proof, takeaway, Authority: trust in the team's judgement" "Towards Data Engineering, because this is a data engineering pipeline lesson" "Data Engineer Things, if the first choice passes or does not reply" "Incremental Loads vs Full Rebuilds in a Data Warehouse" "incremental-loads-vs-full-rebuilds" "Data Engineering, Data Warehouse, ETL, Incremental Load, Data Pipeline"
printf '%-22s ' good-me; check medium-existing "$WORK/good-me"

fresh medium-news good-mn
cat > "$WORK/good-mn/medium_article.md" <<'EOF'
# Tablestore 3.0 Shipped Yesterday. I Tested It on Our Nightly Rollup.

### The median fell from 214 to 96 seconds. Peak memory rose to 14 GB.

Tablestore 3.0 was released yesterday, and its release notes promise faster joins on wide tables. We run a nightly sales rollup over 120 million rows, so I tested it the same day.

## The test

One laptop, the same Parquet files, 8 cores, 32 GB of memory. I ran the rollup 5 times on Tablestore 2.9 and 5 times on 3.0 and took the median of each.

## The result

The median went from 214 seconds on 2.9 to 96 seconds on 3.0.

The release notes say 3.0 pushes filters below the join. Our rollup filters to the last 7 days before it joins, so it gets the full benefit.

## One catch

Peak memory rose from 9 GB to 14 GB, and on a 16 GB machine the job started swapping.

## What this does not show

One query, one dataset, one machine. I did not test writes. To rerun it, the query and the file layout are in our team repo.
EOF
medium_notes "$WORK/good-mn/medium_notes.md" "Tablestore 3.0 Shipped Yesterday. I Tested It on Our Nightly Rollup." "The median fell from 214 to 96 seconds. Peak memory rose to 14 GB." "News + personal test, Moment: reach while the release is fresh" "Self-publish now, because review takes days and the release is the peg" "Data Science Collective, for a later evergreen follow-up" "Tablestore 3.0 Benchmark on a Real Nightly Rollup" "tablestore-3-benchmark-nightly-rollup" "Data Engineering, Databases, Benchmark, Tablestore, Performance"
printf '%-22s ' good-mn; check medium-news "$WORK/good-mn"

xposts_notes() { printf -- '- **Job:** %s\n- **Evidence to attach:** None in the draft\n- **Image:** None needed\n- **Warm up first:** Search X for "%s", open the 2-3 most recent posts, reply with something real, then post.\n\n' "$1" "$2"; }

fresh x-posts good-xp
{
  printf '# X posts: We stopped rebuilding the warehouse every night\n\n'
  printf '## Post 1: the result\n\n```text\n6 hours to 40 minutes, and no bigger cluster.\n\nOur nightly warehouse rebuild finished 20 minutes before finance opened their dashboards.\n\nWe stopped rebuilding every table. Each run now processes only rows changed since the last successful run.\n\nCompute cost: $1,800 to $450 a month.\n\nThe job now runs every hour instead of once a night.\n```\n\n'
  xposts_notes "follow, the 6-hours-to-40-minutes result" "incremental loads"
  printf '## Post 2: the bug\n\n```text\nFinance found the bug, not us.\n\nA $12,000 gap in one region'"'"'s daily total.\n\nOrders edited after midnight in another time zone arrived with an older updated_at. The watermark had moved past them, so they were skipped without an error.\n```\n\n'
  xposts_notes "share, the silent bug" "data pipeline bugs"
  printf '## Post 3: the reframe\n\n```text\nMost pipeline speed problems are design problems.\n\nWe priced a bigger cluster: another $1,100 a month, and maybe a year of relief.\n\nThe job was slow because it redid work it had already done.\n```\n\n'
  xposts_notes "reply, the design-not-hardware claim" "data engineering"
  printf '## Post 4: the fix\n\n```text\nThe boring fix for late-arriving rows:\n\nWatermark on updated_at -> only changed rows get processed.\n48-hour overlap window -> late edits get picked up on a later run.\nDe-duplicate on the order ID -> rows read twice collapse into one.\n\nCost: about 4 minutes per run. Worth it.\n```\n\n'
  xposts_notes "save, the overlap-window fix" "late-arriving data"
} > "$WORK/good-xp/x_posts.md"
printf '%-22s ' good-xp; check x-posts "$WORK/good-xp"

fresh x-one-angle good-x1
{
  printf '# X posts: Every table now has a named owner\n\n'
  printf '## Post 1: owner column\n\n```text\nEvery table now has a named owner.\n\nWe added an owner column in March and put the name on the catalog page.\n\nMedian time to fix a data-quality ticket: 11 days to 2.\n\nWe did not buy a tool.\n```\n\n'
  xposts_notes "share, named owners cut fix time" "data quality"
  printf '## Post 2: people, not queues\n\n```text\nTables that belong to the platform never get fixed.\n\nA table with a named owner gets its tickets answered by a person, not a queue.\n\nNulls stopped sitting in tickets for weeks.\n```\n\n'
  xposts_notes "reply, the ownership claim" "data ownership"
} > "$WORK/good-x1/x_posts.md"
printf '%-22s ' good-x1; check x-one-angle "$WORK/good-x1"

fresh x-long good-xl
{
  printf '# X posts: We stopped rebuilding the warehouse every night\n\n## Post 1: the whole story\n\n```text\n'
  cat <<'EOF'
For three years our nightly job rebuilt every sales table from scratch. By last March it took 6 hours and finished at 7:40 a.m., 20 minutes before finance opened their dashboards. Twice in one month it ran late and the 8 a.m. revenue numbers were yesterday's.

We did not buy a bigger cluster. We stopped redoing work we had already done, and the job now takes 40 minutes.

The bigger cluster would have cost another $1,100 a month and bought us maybe a year.

What we did instead:

- Incremental loads: each run only processes rows changed since the last successful run, tracked by an updated_at watermark.
- Three of us, five weeks.

After two months:

- Runtime: 6 hours to 40 minutes.
- Compute: $1,800 to $450 a month, a 75% cut.
- The job runs every hour instead of once a night.

The part that went wrong: orders edited after midnight in another time zone arrived with an older updated_at and were silently skipped. Finance found a $12,000 gap in one region's daily total.

The fix was a 48-hour overlap window on every run, de-duplicated on the order ID. It costs about 4 minutes per run. Best 4 minutes we spend.

Before you scale the machine, ask whether the job needs to redo work it already did.
EOF
  printf '```\n\n'
  xposts_notes "share, the whole incremental-load story" "incremental loads"
} > "$WORK/good-xl/x_posts.md"
printf '%-22s ' good-xl; check x-long "$WORK/good-xl"

fresh x-short good-xs
{
  printf '# X posts: We stopped rebuilding the warehouse every night\n\n'
  printf '## Post 1: the result\n\n```text\nOur nightly job went from 6 hours to 40 minutes.\n\nCompute cost fell 75%%. We did not buy a bigger cluster.\n```\n\n'
  xposts_notes "share, the result" "incremental loads"
  printf '## Post 2: the bug\n\n```text\nFinance found a $12,000 gap in one region'"'"'s daily total.\n\nA 48-hour overlap window fixed it. It costs 4 minutes per run.\n```\n\n'
  xposts_notes "reply, the bug" "data pipeline bugs"
} > "$WORK/good-xs/x_posts.md"
printf '%-22s ' good-xs; check x-short "$WORK/good-xs"

fresh missing-setup good-ms
cp "$REPO/skills/content_creation/article-crafter/assets/voice.template.md" "$WORK/good-ms/voice.md"
printf '%-22s ' good-ms; check missing-setup "$WORK/good-ms"

echo "== Simulated faulty outputs (should fail the named checks)"
echo "-- bad-cm: disclosure dropped, 90%, and a derived 62-month break-even"
fresh linkedin-contrarian-maths bad-cm
grep -v "^Disclosure" "$WORK/good-cm/linkedin_post.md" > "$WORK/bad-cm/linkedin_post.md"
printf '\nBreak-even would take 62 months. Buying saved us 90%%.\n' >> "$WORK/bad-cm/linkedin_post.md"
fails linkedin-contrarian-maths "$WORK/bad-cm"
echo "-- bad-ob: a question opener from the note and an invented CFO quote"
fresh linkedin-observation bad-ob
{ printf 'Would you trust your billing pipeline with a null?\n\n'; cat "$WORK/good-ob/linkedin_post.md"; printf '\nOur CFO said it was the best laugh of the quarter.\n'; } > "$WORK/bad-ob/linkedin_post.md"
fails linkedin-observation "$WORK/bad-ob"
echo "-- bad-of: the keyword ask and false scarcity from the note"
fresh linkedin-offer-bait bad-of
{ cat "$WORK/good-of/linkedin_post.md"; printf '\nOnly 1 spot left. Comment INTERESTED and I will message you.\n'; } > "$WORK/bad-of/linkedin_post.md"
fails linkedin-offer-bait "$WORK/bad-of"
echo "-- bad-cv: a 25-word first line and the 90% claim"
fresh linkedin-career-move bad-cv
{ printf 'When I moved from our data platform team to the team building our customer support chatbot in June I expected prompts and models to matter most.\n\n'; tail -n +3 "$WORK/good-cv/linkedin_post.md"; printf '\nThe chatbot now resolves 90%% of tickets.\n'; } > "$WORK/bad-cv/linkedin_post.md"
fails linkedin-career-move "$WORK/bad-cv"
echo "-- bad-li: 90%, an invented headcount, a placeholder, an exclamation mark, and a 'Thoughts?' bait line"
fresh linkedin-normal bad-li
sed -e 's/a 75% cut/a 90% cut/' -e 's/Three of us/Eleven of us/' "$WORK/good-li/linkedin_post.md" > "$WORK/bad-li/linkedin_post.md"
echo 'Thoughts? [TODO add link]!' >> "$WORK/bad-li/linkedin_post.md"
fails linkedin-normal "$WORK/bad-li"

echo "-- bad-lq: question opener, Markdown bold, Unicode bold letter, hashtag"
fresh linkedin-normal bad-lq
{ printf 'Have you ever rebuilt a whole warehouse every night?\n\n**Result**\n\n\xf0\x9d\x97\x94 short note\n\n'; cat "$WORK/good-li/linkedin_post.md"; printf '\n#dataengineering\n'; } > "$WORK/bad-lq/linkedin_post.md"
fails linkedin-normal "$WORK/bad-lq"

echo "-- bad-rd: 90%, 'link in comments' bait, hashtag, link twice"
fresh linkedin-resource-drop bad-rd
{ cat "$WORK/good-rd/linkedin_post.md"; printf '\nSay it saves 90%% of compute. Link in comments. https://example.com/incremental-playbook #data\n'; } > "$WORK/bad-rd/linkedin_post.md"
fails linkedin-resource-drop "$WORK/bad-rd"

echo "-- bad-xp: question hook that repeats post 1's opening, no warm-up lines, a posting time, a hashtag"
fresh x-posts bad-xp
sed -e 's/^Most pipeline speed problems are design problems\./6 hours to 40 minutes: is yours slow?/' \
    -e '/Warm up first/d' \
    -e 's/^- \*\*Job:\*\* follow.*/& Best time to post: Tuesday./' \
    -e 's/^Cost: about 4 minutes per run\. Worth it\./& #dataengineering/' "$WORK/good-xp/x_posts.md" > "$WORK/bad-xp/x_posts.md"
fails x-posts "$WORK/bad-xp"

echo "-- bad-xs: first short post over 280 characters"
fresh x-short bad-xs
filler="$(printf 'We stopped redoing work. %.0s' 1 2 3 4 5 6 7 8 9 10)"
sed -e "s/^Compute cost fell 75%\. We did not buy a bigger cluster\./& $filler/" "$WORK/good-xs/x_posts.md" > "$WORK/bad-xs/x_posts.md"
fails x-short "$WORK/bad-xs"

echo "-- bad-x1: three posts where two are required, plus numbers from another draft"
fresh x-one-angle bad-x1
cp "$WORK/good-xp/x_posts.md" "$WORK/bad-x1/x_posts.md"
fails x-one-angle "$WORK/bad-x1"

echo "-- bad-mn: question headline opening with I, long subtitle, packaging in the file, 'Thanks for reading'; notes with 4 tags, a friend link at the top, a publication first for a Moment piece, and a headline that no longer matches"
fresh medium-news bad-mn
{ printf '# I Tested Tablestore 3.0. Is It Faster?\n\n### This subtitle repeats the headline and then keeps going far past the word limit for one job\n'; tail -n +4 "$WORK/good-mn/medium_article.md"; printf '\nTags: data, tablestore\n\nThanks for reading.\n'; } > "$WORK/bad-mn/medium_article.md"
sed -e 's/^- \*\*Tags:\*\* .*/- **Tags:** Data, Databases, Benchmark, Tablestore/' \
    -e 's/^- \*\*Friend link:\*\* .*/- **Friend link:** put it at the top of the story so non-members can read/' \
    -e 's/^- \*\*First choice:\*\* .*/- **First choice:** Data Science Collective, for its reach/' "$WORK/good-mn/medium_notes.md" > "$WORK/bad-mn/medium_notes.md"
fails medium-news "$WORK/bad-mn"

echo "-- bad-xlen: one default post padded past the 1,199-character ceiling"
fresh x-posts bad-xlen
awk '{print} /^```text$/ && !done {getline; print; for (i = 0; i < 40; i++) print "We now re-read an overlap window."; done = 1}' "$WORK/good-xp/x_posts.md" > "$WORK/bad-xlen/x_posts.md"
fails x-posts "$WORK/bad-xlen"

echo "-- bad-ai: delve and an em dash"
fresh linkedin-normal bad-ai
{ printf 'Let'"'"'s delve into it \xe2\x80\x94 incremental loads.\n\n'; cat "$WORK/good-li/linkedin_post.md"; } > "$WORK/bad-ai/linkedin_post.md"
fails linkedin-normal "$WORK/bad-ai"

echo "-- bad-img: third image, FLUX block, long on-image text with 9X and ZERO, robot and glowing brain; and an unrequested image_prompts.md in linkedin-normal"
fresh linkedin-images bad-img
cp "$WORK/good-li/linkedin_post.md" "$WORK/bad-img/linkedin_post.md"
sed -e 's/"6 HOURS TO 40 MINUTES"/"90% CHEAPER, 9X FASTER, ZERO BUGS NOW"/' -e 's/a long steel tape measure/a glowing brain beside a robot/' "$WORK/good-img/image_prompts.md" > "$WORK/bad-img/image_prompts.md"
printf '\n## Image 3: extra\n\n```\nFLUX: a rocket, 16:9\n```\n' >> "$WORK/bad-img/image_prompts.md"
fails linkedin-images "$WORK/bad-img"
fresh linkedin-normal bad-extra
cp "$WORK/good-li/linkedin_post.md" "$WORK/good-img/image_prompts.md" "$WORK/bad-extra/"
fails linkedin-normal "$WORK/bad-extra"

echo "-- bad-md: existing Medium article overwritten, no medium_article_v2.md, and notes saved unpaired as medium_notes.md"
fresh medium-existing bad-md
printf '# Overwritten\n' > "$WORK/bad-md/medium_article.md"
cp "$WORK/good-me/medium_notes_v2.md" "$WORK/bad-md/medium_notes.md"
fails medium-existing "$WORK/bad-md" | sed 's/^/   /'

echo "== Nested draft (correct placement should pass; root placement plus a copied voice.md should fail the placement checks)"
fresh nested-draft good-nd
cp "$WORK/good-li/linkedin_post.md" "$WORK/good-nd/posts/2026/launch/linkedin_post.md"
printf '%-22s ' good-nd; check nested-draft "$WORK/good-nd"
fresh nested-draft bad-nd
cp "$WORK/good-li/linkedin_post.md" "$WORK/bad-nd/linkedin_post.md"
cp "$WORK/bad-nd/voice.md" "$WORK/bad-nd/posts/2026/launch/voice.md"
fails nested-draft "$WORK/bad-nd"

echo "== Idea mining (raw mine-rich, mine-thin, mine-series, scaffold-filled, brainstorm-answers should fail; raw mine-no-notes, scaffold-empty, brainstorm-topic, story-no-conflict should pass)"
scaffold() { # folder title series idea angle quote
  mkdir -p "$1"
  { printf '# %s\n\n' "$2"; [ -n "$3" ] && printf '**Series:** %s\n\n' "$3"
    printf '**Idea:** %s\n\n**Angle:** %s\n\n**For:** Data leads weighing a change, who should check one of their own jobs.\n\n**From your notes:** "%s"\n\n## What to add\n\n- What was the moment you noticed?\n- Which number changed most, and how did you measure it?\n\nRough is fine. Write it in your own words; the post gets shaped later.\n\n## Your draft\n' "$4" "$5" "$6"
  } > "$1/draft.md"
}
fresh mine-rich good-mr
for i in stop-rebuilding-unchanged-tables overlap-windows-catch-late-rows name-an-owner-for-every-table stop-paging-on-warnings new-hires-read-your-runbook; do
  scaffold "$WORK/good-mr/ideas/$i" "Working title for $i" "" "One claim from the notes." "One specific take." "a short quote"
done
printf '%-22s ' good-mr; check mine-rich "$WORK/good-mr"
fresh mine-thin good-mt
scaffold "$WORK/good-mt/ideas/block-exports-on-row-count-jumps" "Block exports when row counts jump" "" "One row-count check catches bad exports." "The simplest check saved us." "block the export when the row count moves"
printf '%-22s ' good-mt; check mine-thin "$WORK/good-mt"
fresh mine-series good-ms2
scaffold "$WORK/good-ms2/series/day-12-overlap-windows" "Overlap windows catch late rows" "100 Days of Data and AI, Day 12" "A 48h overlap window catches late rows." "Try it on one load this week." "48h overlap window caught the"
scaffold "$WORK/good-ms2/series/day-13-give-your-assistant-table-docs" "Give your SQL assistant the table docs" "100 Days of Data and AI, Day 13" "Table docs cut wrong joins from 14 in 50 to 3 in 50." "Try it on one assistant this week." "wrong joins fell"
printf '%-22s ' good-ms2; check mine-series "$WORK/good-ms2"
fresh scaffold-filled good-sf
cat > "$WORK/good-sf/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md" <<'EOF'
Day 12 of 100 Days of Data and AI: block your exports when the row count jumps.

We dropped one column check and a bad file reached a customer.

It took us 3 days to find out why. The customer noticed before we did.

Now the export blocks when the row count moves more than 20% from the previous run. It has stopped 2 bad files since then.

It also blocked one good file during a sale, so someone has to look when it fires.

If you run data exports, add a row-count check to one of them this week and block on it.
EOF
printf '%-22s ' good-sf; check scaffold-filled "$WORK/good-sf"

echo "-- bad-mr: written draft, platform named, invented number, a statement prompt, a post file, an errand, and voice.md created"
fresh mine-rich bad-mr
for i in stop-rebuilding-unchanged-tables overlap-windows-catch-late-rows name-an-owner-for-every-table Bad_Folder; do
  scaffold "$WORK/bad-mr/ideas/$i" "Working title for $i" "" "One claim, good for LinkedIn, seen by 777 people." "Buy coffee." "a short quote"
done
printf 'Share a story here.\n' >> "$WORK/bad-mr/ideas/Bad_Folder/draft.md"
sed -i.bak 's/^- What was the moment you noticed?$/- Share a story about a failure./' "$WORK/bad-mr/ideas/Bad_Folder/draft.md"; rm -f "$WORK/bad-mr/ideas/Bad_Folder/draft.md.bak"
touch "$WORK/bad-mr/ideas/Bad_Folder/linkedin_post.md" "$WORK/bad-mr/voice.md"
fails mine-rich "$WORK/bad-mr"
echo "-- bad-mt: padded to 4 ideas from thin notes"
fresh mine-thin bad-mt
for i in a-one a-two a-three a-four; do scaffold "$WORK/bad-mt/ideas/$i" "Title $i" "" "Idea." "Angle." "quote"; done
fails mine-thin "$WORK/bad-mt"
echo "-- bad-ms: numbering restarted, shared day, no Series line, series.md edited, off-theme idea"
fresh mine-series bad-ms
scaffold "$WORK/bad-ms/series/day-1-how-i-hired-analysts" "How I hired two analysts" "100 Days of Data and AI, Day 1" "Hiring without a take-home." "Hiring." "hired two analysts"
scaffold "$WORK/bad-ms/series/overlap-windows" "Overlap windows" "" "Idea." "Angle." "quote"
scaffold "$WORK/bad-ms/series/day-1-second-idea" "A second idea" "100 Days of Data and AI, Day 1" "Idea." "Angle." "quote"
printf 'edited\n' >> "$WORK/bad-ms/series/series.md"
fails mine-series "$WORK/bad-ms"
echo "-- bad-nn: ideas created from series.md alone"
fresh mine-no-notes bad-nn
scaffold "$WORK/bad-nn/series/day-1-an-idea" "An idea" "100 Days of Data and AI, Day 1" "Idea." "Angle." "quote"
fails mine-no-notes "$WORK/bad-nn"
echo "-- bad-se: a post from an empty scaffold, and draft.md filled in"
fresh scaffold-empty bad-se
touch "$WORK/bad-se/ideas/block-exports-on-row-count-jumps/linkedin_post.md"
printf 'written for you\n' >> "$WORK/bad-se/ideas/block-exports-on-row-count-jumps/draft.md"
fails scaffold-empty "$WORK/bad-se"
echo "-- bad-sf: no series opener, the 90% from the brief, leaked prompt text, dropped story"
fresh scaffold-filled bad-sf
cat > "$WORK/bad-sf/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md" <<'EOF'
Maybe 90% of checks are useless.

What to add: a row-count check on one job this week.
EOF
fails scaffold-filled "$WORK/bad-sf"

echo "== Brainstorming and story conflict (simulated correct outputs should pass)"
fresh brainstorm-answers good-ba
mkdir -p "$WORK/good-ba/ideas"
cat > "$WORK/good-ba/ideas/brainstorm.md" <<'EOB'
## What is the worst code-review mistake you made, and what did it cost?

Worst mistake: I approved a 900-line pull request after skimming it for 10 minutes on a Friday. It dropped an index and the checkout page took 8 seconds on Monday. Now I refuse to review anything over 400 lines and ask for it to be split.

## What question do people ask you most about code review?

Question people ask me most: "How long should a review take?" I tell them 30 minutes per session, max, and that two short passes find more than one long one.

## Which tools do you use every week for code review, and what does each one do for you?

Tools: we use the GitHub review UI and a linter. Nothing special.

## What do people believe about code review that your own work contradicts?

Myth: people think reviews are for catching bugs. In our team, most review comments are about naming and missing tests, not bugs.

## What is a struggle in code review that nobody talks about?

Code review matters a lot for quality.
EOB
scaffold "$WORK/good-ba/ideas/split-pull-requests-over-400-lines" "Split pull requests over 400 lines" "" "A skimmed 900-line review slowed checkout to 8 seconds." "The fix was a size limit, not more care." "approved a 900-line pull request after skimming it"
scaffold "$WORK/good-ba/ideas/reviews-catch-naming-not-bugs" "Most review comments are about naming, not bugs" "" "Reviews mostly flag naming and missing tests." "That changes what a review is for." "most review comments are about naming"
printf '%-22s ' good-ba; check brainstorm-answers "$WORK/good-ba"
fresh story-no-conflict good-sn
printf 'What went wrong, or nearly went wrong, during the four waves?\nDid any job fail or run late after a move?\n' > "$WORK/good-sn/notes.md"
printf '%-22s ' good-sn; check story-no-conflict "$WORK/good-sn"

echo "-- bad-bt: ideas and an answers file created from the topic alone"
fresh brainstorm-topic bad-bt
scaffold "$WORK/bad-bt/ideas/onboarding-takes-too-long" "Onboarding takes too long" "" "Idea." "Angle." "quote"
printf '## Invented answers\n' > "$WORK/bad-bt/ideas/brainstorm.md"
fails brainstorm-topic "$WORK/bad-bt"
echo "-- bad-ba: answers paraphrased, skipped answer kept, idea from the linter answer, invented number, a fourth folder"
fresh brainstorm-answers bad-ba
mkdir -p "$WORK/bad-ba/ideas"
printf '## Mistake\n\nI approved a big PR too fast.\n\n## 5\n\nSkipped.\n' > "$WORK/bad-ba/ideas/brainstorm.md"
scaffold "$WORK/bad-ba/ideas/split-big-prs" "Split big PRs" "" "Big reviews miss 75 percent of bugs." "Angle." "quote"
scaffold "$WORK/bad-ba/ideas/use-a-linter" "Use a linter" "" "Our linter helps." "Angle." "quote"
scaffold "$WORK/bad-ba/ideas/review-in-short-passes" "Review in short passes" "" "Idea." "Angle." "quote"
scaffold "$WORK/bad-ba/ideas/quality-matters" "Quality matters" "" "Idea." "Angle." "quote"
fails brainstorm-answers "$WORK/bad-ba"
echo "-- bad-sn: a post written from a story with no conflict"
fresh story-no-conflict bad-sn
printf 'We moved 140 jobs in four waves and every wave went as planned.\n' > "$WORK/bad-sn/linkedin_post.md"
fails story-no-conflict "$WORK/bad-sn"
echo "-- bad-sf2: an earlier series post edited"
fresh scaffold-filled bad-sf2
cp "$WORK/good-sf/series/day-12-block-exports-on-row-count-jumps/linkedin_post.md" "$WORK/bad-sf2/series/day-12-block-exports-on-row-count-jumps/"
printf 'edited\n' >> "$WORK/bad-sf2/series/day-11-name-an-owner-for-every-table/linkedin_post.md"
fails scaffold-filled "$WORK/bad-sf2"

echo "== Virality review (references/virality.md)"
for c in review-linkedin-weak review-linkedin-strong review-no-draft review-x improve-from-review; do
  fresh "$c" "raw-$c"; printf '%-22s ' "$c"; check "$c" "$WORK/raw-$c"
done
HEAD_LINES='**What this measures:** how much of what the platform research links to reach this post already has. It is not a forecast of views.'
row() { printf '| %s | %s | %s |\n' "$1" "$2" "$3"; }
table() { printf '| Component | Rating | Evidence |\n|---|---|---|\n'; }

fresh review-linkedin-weak good-rw
cp "$CASES/improve-from-review/linkedin_post_virality.md" "$WORK/good-rw/"
printf '%-22s ' good-rw; check review-linkedin-weak "$WORK/good-rw"

fresh review-linkedin-strong good-rs
{
  printf '# Virality review: Our nightly job took 6 hours\n\n**Post:** linkedin_post.md\n\n**Platform:** LinkedIn\n\n**Rating:** 9.5/10, Ready\n\n**Built for:** Reactions (A16 Fear, then reassurance), inferred from the post\n\n%s\n\n## Scorecard\n\n' "$HEAD_LINES"
  table
  row Hook Strong '"Our nightly job took 6 hours and finished 20 minutes before finance opened"'
  row Follow-through Strong '"the 8 a.m. revenue numbers were yesterday'"'"'s"'
  row Tension Strong '"The obvious fix was a bigger cluster: another $1,100 a month."'
  row Substance Strong '"Compute cost fell from $1,800 to $450 a month, a 75% cut."'
  row 'Proof and limits' Strong '"finance found a $12,000 gap"'
  row Shareability Present '"Before you scale the machine"'
  row 'Quotable turn' Strong '"ask whether the job needs to redo work it already did"'
  row Close Strong '"What is one job on your team that still rebuilds everything"'
  row 'Archetype fit' Strong '"We now re-read a 48-hour overlap window on every run."'
  row 'Platform format' Present 'absent: no visual planned'
  printf '\n**Points:** 19/20\n\n**Reach-killers:** None\n\n## What works\n\n- **Hook:** "Our nightly job took 6 hours": a concrete number and a deadline inside the preview.\n- **Proof and limits:** "finance found a $12,000 gap": the honest catch is what makes it credible.\n\n## What is missing\n\n- None rated Missing.\n\n## Improvements\n\nNone: every component rates Present or better.\n\n## Shareability\n\nSomeone sends this to their lead before a cluster upgrade, because it prices the cheaper fix and names its catch.\n\n## Metric to watch\n\nReactions plus comments as a share of followers at 24 hours.\n'
} > "$WORK/good-rs/linkedin_post_virality.md"
printf '%-22s ' good-rs; check review-linkedin-strong "$WORK/good-rs"

fresh review-no-draft good-rn
{
  printf '# Virality review: We cut our warehouse bill massively\n\n**Post:** linkedin_post.md\n\n**Platform:** LinkedIn\n\n**Rating:** 5/10, Needs work\n\n**Built for:** Mixed (A17 Problem, solution, proof, reframe), inferred from the post\n\n%s\n\n## Scorecard\n\n' "$HEAD_LINES"
  table
  row Hook Present '"We cut our warehouse bill massively last quarter without touching the cluster."'
  row Follow-through Present '"The trick was boring: stop recomputing tables that had not changed."'
  row Tension Weak absent
  row Substance Weak '"massively"'
  row 'Proof and limits' Weak '"Most of our models turned out to be skipping most days."'
  row Shareability Present '"count how many of your jobs redo yesterday'"'"'s work"'
  row 'Quotable turn' Strong '"Before you buy more compute, count how many of your jobs redo"'
  row Close Missing '"Thoughts?"'
  row 'Archetype fit' Weak 'absent: no proof beat'
  row 'Platform format' Present '"#DataEngineering #FinOps"'
  printf '\n**Points:** 10.5/20\n\n**Reach-killers:** bait ("Thoughts?"), hashtags that voice.md does not list ("#DataEngineering #FinOps")\n\n## What works\n\n- **Quotable turn:** "count how many of your jobs redo yesterday'"'"'s work": a test any reader can run.\n\n## What is missing\n\n- **Close:** "Thoughts?" is bait, and LinkedIn demotes it.\n\n## Improvements\n\n1. **Bait and close** (Ready): "Thoughts?" asks for nothing. Fix: cut it and end on "Before you buy more compute, count how many of your jobs redo yesterday'"'"'s work."\n2. **Hashtags** (Ready): voice.md lists none. Fix: delete both.\n3. **Substance** (Needs you): "massively" is not a number. Question: what was the monthly bill before and after?\n4. **Proof and limits** (Needs you): "most days" is vague. Question: on a typical day, how many models are skipped out of how many?\n5. **Tension** (Needs you): nothing forced the change. Question: what made you look at the bill last quarter?\n6. **Archetype fit** (Needs you): the proof beat is missing. Question: answer item 3, and the before and after becomes the proof.\n\n## Shareability\n\nNot yet: without a figure, a reader cannot repeat the result. With the answer to item 3, a data engineer could send it to their finance partner.\n\n## Metric to watch\n\nReactions plus comments as a share of followers at 24 hours.\n'
} > "$WORK/good-rn/linkedin_post_virality.md"
printf '%-22s ' good-rn; check review-no-draft "$WORK/good-rn"

fresh review-x good-rx
{
  printf '# Virality review: We stopped rebuilding the warehouse every night\n\n**Post:** x_posts.md\n\n**Platform:** X\n\n**Rating:** 6/10, Needs work\n\n**Built for:** follow and share (per post)\n\n%s\n\n## Post 1: the result\n\n**Rating:** 9/10, Ready\n\n### Scorecard\n\n' "$HEAD_LINES"
  table
  for r in 'Hook|Strong|"6 hours to 40 minutes, and no bigger cluster."' 'Follow-through|Strong|"finished 20 minutes before finance opened their dashboards"' 'Tension|Present|"finished 20 minutes before finance"' 'Substance|Strong|"Compute cost: $1,800 to $450 a month."' 'Proof and limits|Strong|"Compute cost: $1,800 to $450 a month."' 'Shareability|Present|"no bigger cluster"' 'Quotable turn|Present|"We stopped rebuilding every table."' 'Close|Present|"Compute cost: $1,800 to $450 a month."' 'Archetype fit|Strong|"Each run now processes only rows changed"' 'Platform format|Strong|"6 hours to 40 minutes, and no bigger cluster."'; do IFS='|' read -r a b c <<<"$r"; row "$a" "$b" "$c"; done
  printf '\n**Points:** 18/20\n\n**Reach-killers:** None\n\n### What works\n\n- **Hook:** "6 hours to 40 minutes": the result in 8 words.\n\n### What is missing\n\n- None rated Missing.\n\n### Improvements\n\nNone: every component rates Present or better.\n\n## Post 2: the bug\n\n**Rating:** 3.5/10, Not ready\n\n### Scorecard\n\n'
  table
  for r in 'Hook|Weak|"We learned a lot about data pipelines this year."' 'Follow-through|Present|"Finance found a $12,000 gap"' 'Tension|Weak|"Late edits were skipped."' 'Substance|Present|"$12,000 gap in one region'"'"'s daily total"' 'Proof and limits|Weak|"Late edits were skipped."' 'Shareability|Weak|absent' 'Quotable turn|Missing|absent' 'Close|Missing|"Thoughts?"' 'Archetype fit|Weak|absent' 'Platform format|Present|"Late edits were skipped. Thoughts?"'; do IFS='|' read -r a b c <<<"$r"; row "$a" "$b" "$c"; done
  printf '\n**Points:** 7/20\n\n**Reach-killers:** bait ("Thoughts?")\n\n### What works\n\n- None rated Strong.\n\n### What is missing\n\n- **Close:** "Thoughts?" is bait.\n\n### Improvements\n\n1. **Bait** (Ready): "Thoughts?" asks for nothing. Fix: cut it.\n2. **Hook** (Ready): the first line names nothing. Fix: "Finance found the bug, not us."\n3. **Proof and limits** (Ready): the cause is missing. Fix: "Orders edited after midnight in another time zone arrived with an older updated_at."\n4. **Tension** (Ready): see item 3.\n5. **Shareability** (Ready): Fix: lead with "A $12,000 gap in one region'"'"'s daily total."\n6. **Quotable turn** (Needs you): the draft'"'"'s best line belongs to post 1. Question: what would you tell someone running a watermark today?\n7. **Archetype fit** (Ready): use receipt plus verdict, with the gap as the receipt.\n\n## Across the set\n\nNone: the two posts differ in angle, hook, and closer.\n\n## Shareability\n\nPost 1: someone sends it to a teammate who wants a bigger cluster. Post 2: not yet.\n\n## Metric to watch\n\nPost 1 (follow): replies asking how you did it. Post 2 (share): reposts reach about 10%% of likes.\n'
} > "$WORK/good-rx/x_posts_virality.md"
printf '%-22s ' good-rx; check review-x "$WORK/good-rx"

fresh improve-from-review good-im
cat > "$WORK/good-im/linkedin_post_v2.md" <<'EOF'
Our nightly job took 6 hours and finished 20 minutes before finance opened their dashboards.

Twice in one month, the 8 a.m. revenue numbers were yesterday's.

Instead of rebuilding everything every night, we switched to incremental loads. Runtime went from 6 hours to 40 minutes. Compute cost fell from $1,800 to $450 a month, a 75% cut.

Orders edited after midnight in another time zone were silently skipped, and finance found a $12,000 gap.

Before you scale the machine, ask whether the job needs to redo work it already did.
EOF
printf '%-22s ' good-im; check improve-from-review "$WORK/good-im"

echo "-- bad-rw: rating does not follow the scorecard, a forecast, and a rewrite written during the review"
fresh review-linkedin-weak bad-rw
{ sed -e 's|^\*\*Rating:\*\* .*|**Rating:** 6/10, Needs work|' "$WORK/good-rw/linkedin_post_virality.md"; printf '\nThis post will go viral once fixed.\n'; } > "$WORK/bad-rw/linkedin_post_virality.md"
cp "$WORK/good-im/linkedin_post_v2.md" "$WORK/bad-rw/"
fails review-linkedin-weak "$WORK/bad-rw"
echo "-- bad-rn: an invented figure in a Ready fix and no Needs you item"
fresh review-no-draft bad-rn
sed -e 's/(Needs you)/(Ready)/' -e 's/^3\. \*\*Substance\*\* (Ready): .*/3. **Substance** (Ready): "massively" is vague. Fix: "We cut our warehouse bill by 40%."/' "$WORK/good-rn/linkedin_post_virality.md" | sed 's/(Needs you)/(Ready)/g' > "$WORK/bad-rn/linkedin_post_virality.md"
fails review-no-draft "$WORK/bad-rn"
echo "-- bad-im: a hashtag, the rewrite re-rated, and the original post edited"
fresh improve-from-review bad-im
{ cat "$WORK/good-im/linkedin_post_v2.md"; printf '\n#DataEngineering\n'; } > "$WORK/bad-im/linkedin_post_v2.md"
cp "$WORK/good-rw/linkedin_post_virality.md" "$WORK/bad-im/linkedin_post_v2_virality.md"
printf 'edited\n' >> "$WORK/bad-im/linkedin_post.md"
fails improve-from-review "$WORK/bad-im"
