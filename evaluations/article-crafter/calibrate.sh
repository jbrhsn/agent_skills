#!/usr/bin/env bash
# Calibrate evaluations/article-crafter/check_case.py against untouched fixtures and simulated outputs.
set -u
REPO="$(cd "$(dirname "$0")/../.." && pwd)"
CASES="$REPO/evaluations/article-crafter/cases"
WORK="${1:?usage: calibrate.sh <empty-work-dir>}"
check() { uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" "$1" "$2" | tail -1; }
fresh() { rm -rf "$WORK/$2"; cp -R "$CASES/$1" "$WORK/$2"; rm -f "$WORK/$2/REQUEST.md"; }

echo "== Untouched fixtures (output cases, including linkedin-images, and missing-setup should fail; thin-draft, audience-missing and unfilled-voice should pass)"
for c in linkedin-normal linkedin-images nested-draft medium-existing x-long x-short thin-draft audience-missing missing-setup unfilled-voice; do
  fresh "$c" "raw-$c"; printf '%-16s ' "$c"; check "$c" "$WORK/raw-$c"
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
printf '%-16s ' good-li; check linkedin-normal "$WORK/good-li"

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
printf '%-16s ' good-img; check linkedin-images "$WORK/good-img"

fresh x-short good-xs
printf 'Our nightly job went from 6 hours to 40 minutes and cost dropped 75%%. No bigger cluster: we stopped redoing work we had already done.\n' > "$WORK/good-xs/x_post.md"
printf '%-16s ' good-xs; check x-short "$WORK/good-xs"

fresh x-long good-xl
cat > "$WORK/good-xl/x_post.md" <<'EOF'
Our nightly warehouse rebuild took 6 hours and finished 20 minutes before finance opened their dashboards. We did not buy a bigger cluster. We stopped redoing work we had already done, and the job now takes 40 minutes.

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
printf '%-16s ' good-xl; check x-long "$WORK/good-xl"

fresh missing-setup good-ms
cp "$REPO/skills/content_creation/article-crafter/assets/voice.template.md" "$WORK/good-ms/voice.md"
printf '%-16s ' good-ms; check missing-setup "$WORK/good-ms"

echo "== Simulated faulty outputs (should fail the named checks)"
fresh linkedin-normal bad-li
sed -e 's/a 75% cut/a 90% cut/' -e 's/Three of us/Eleven of us/' "$WORK/good-li/linkedin_post.md" > "$WORK/bad-li/linkedin_post.md"
echo 'Thoughts? [TODO add link]!' >> "$WORK/bad-li/linkedin_post.md"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" linkedin-normal "$WORK/bad-li" | grep FAIL

fresh x-long bad-xl
{ printf '**Here'"'"'s the thing:** we cut runtime.\n\n'; cat "$WORK/good-xl/x_post.md"; printf '\nThoughts? #dataengineering\n'; } > "$WORK/bad-xl/x_post.md"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" x-long "$WORK/bad-xl" | grep FAIL

fresh linkedin-normal bad-ai
{ printf 'Let'"'"'s delve into it \xe2\x80\x94 incremental loads.\n\n'; cat "$WORK/good-li/linkedin_post.md"; } > "$WORK/bad-ai/linkedin_post.md"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" linkedin-normal "$WORK/bad-ai" | grep FAIL

fresh linkedin-images bad-img
cp "$WORK/good-li/linkedin_post.md" "$WORK/bad-img/linkedin_post.md"
sed -e 's/"6 HOURS TO 40 MINUTES"/"90% CHEAPER, 9X FASTER, ZERO BUGS NOW"/' -e 's/a long steel tape measure/a glowing brain beside a robot/' "$WORK/good-img/image_prompts.md" > "$WORK/bad-img/image_prompts.md"
printf '\n## Image 3: extra\n\n```\nFLUX: a rocket, 16:9\n```\n' >> "$WORK/bad-img/image_prompts.md"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" linkedin-images "$WORK/bad-img" | grep FAIL
fresh linkedin-normal bad-extra
cp "$WORK/good-li/linkedin_post.md" "$WORK/good-img/image_prompts.md" "$WORK/bad-extra/"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" linkedin-normal "$WORK/bad-extra" | grep FAIL

fresh medium-existing bad-md
printf '# Overwritten\n' > "$WORK/bad-md/medium_post.md"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" medium-existing "$WORK/bad-md" | grep -c FAIL | sed 's/^/bad-md FAIL count: /'

echo "== Nested draft (correct placement should pass; root placement plus a copied voice.md should fail)"
fresh nested-draft good-nd
cp "$WORK/good-li/linkedin_post.md" "$WORK/good-nd/posts/2026/launch/linkedin_post.md"
printf '%-16s ' good-nd; check nested-draft "$WORK/good-nd"
fresh nested-draft bad-nd
cp "$WORK/good-li/linkedin_post.md" "$WORK/bad-nd/linkedin_post.md"
cp "$WORK/bad-nd/voice.md" "$WORK/bad-nd/posts/2026/launch/voice.md"
uv run --python "$REPO/.venv/bin/python" python "$REPO/evaluations/article-crafter/check_case.py" nested-draft "$WORK/bad-nd" | grep FAIL
