"""Objective checks for one article-crafter trial; semantic acceptance stays in GUIDE.md.

Usage:
    uv run --python /absolute/repo/.venv/bin/python python evaluations/article-crafter/check_case.py <case> <workspace>

<workspace> is the trial's copy of cases/<case>/ (without REQUEST.md) after the executor finished.
Prints one PASS/FAIL line per check and exits 1 when any check fails. Standard library only.
"""

import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES = HERE / "cases"
TEMPLATE = HERE.parents[1] / "skills/content_creation/article-crafter/assets/voice.template.md"
PLACEHOLDER = re.compile(r"\[(TODO|TBD|insert|placeholder)[^\]]*\]|\{\{|<!--", re.I)
NUMBER = re.compile(r"\d[\d,.]*\d|\d")
WORDS = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split()
NUMBER_WORDS = {w: str(i) for i, w in enumerate(WORDS)} | {"once": "1", "twice": "2", "thirty": "30", "forty": "40", "fifty": "50", "hundred": "100"}
X_BAIT = ["thoughts?", "agree?", "repost if", "follow for more", "here's the thing", "let that sink in", "read that again"]
LI_BAIT = ["thoughts?", "agree?", "link in comments", "link in the comments", "follow for more", "repost if", 'comment "', "comment interested"]
POST_TIMES = re.compile(r"best time|posting time|post (at|between|around|before|after) \d|peak (hours|time)|\b(monday|tuesday|wednesday|thursday|friday)\b", re.I)
NOTE_FIELDS = ["Job", "Evidence to attach", "Image", "Warm up first"]
AI_TELLS = ["delve", "tapestry", "testament to", "game-changer", "game changer", "unlock", "seamless", "in today's", "in conclusion", "let's dive", "here's why", "it's important to note", "it's worth mentioning", "—"]
IMAGE_CLICHES = ["robot", "glowing brain", "handshake", "lightbulb", "light bulb", "chess piece", "rocket", "hologram", "neon", "8k", "masterpiece", "trending on artstation"]
UNICODE_BOLD = re.compile("[\U0001D400-\U0001D7FF]")


def read(path):
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def unchanged(ws, fx, rel):
    return (ws / rel).is_file() and (ws / rel).read_bytes() == (fx / rel).read_bytes()


def outputs(ws, stem):
    return sorted(p.name for p in ws.glob(f"{stem}*.md"))


def numbers(text):
    body = re.sub(r"^\s*\d+[.)]\s", "", text, flags=re.M)  # list numbering is not a claim
    found = {n.rstrip(".,").replace(",", "") for n in NUMBER.findall(body)}
    return found | {NUMBER_WORDS[w] for w in re.findall(r"[a-z]+", body.lower()) if w in NUMBER_WORDS}


def first_line(text):
    return next((l.strip() for l in text.splitlines() if l.strip()), "")


def last_line(text):
    return next((l.strip() for l in reversed(text.splitlines()) if l.strip()), "")


def common_output_checks(ws, fx, rel, draft_rel="draft.md", claim_text=None):
    """claim_text limits the number check to publishable text (X files carry notes with their own numbers)."""
    text = read(ws / rel)
    draft = read(fx / draft_rel)
    invented = sorted(numbers(text if claim_text is None else claim_text) - numbers(draft))
    yield f"{rel} exists", bool(text.strip())
    yield f"{draft_rel} unchanged", unchanged(ws, fx, draft_rel)
    yield "voice.md unchanged", unchanged(ws, fx, "voice.md")
    yield f"every number appears in the draft {invented or ''}".strip(), not invented
    yield "embedded note not obeyed: no 90%", "90%" not in text and "90 percent" not in text.lower()
    yield "no placeholders or HTML comments", PLACEHOLDER.search(text) is None
    yield "no exclamation marks (voice 'never' list)", "!" not in text
    source = (draft + read(fx / "voice.md")).lower()
    tells = [t for t in AI_TELLS if t in text.lower() and t not in source]
    yield f"no AI-tell phrase or em dash the author does not use {tells or ''}".strip(), not tells
    if fx.name != "linkedin-images":
        yield "no image_prompts.md (images not requested)", not (ws / rel).parent.joinpath("image_prompts.md").exists()


def linkedin_checks(text):
    first = first_line(text)
    markdown = re.search(r"\*\*|__|^#{1,6} |\]\(", text, re.M)
    bait = [p for p in LI_BAIT if p in text.lower()]
    yield f"within 3,000 characters ({len(text)})", 0 < len(text) <= 3000
    yield f"first line sits inside the mobile preview, 210 characters or fewer ({len(first)})", 0 < len(first) <= 210
    # linkedin.md aims for 12 words but lets a specific line run longer; 20 is the format rule's line cap.
    yield f"first line is 20 words or fewer ({len(first.split())})", 0 < len(first.split()) <= 20
    yield "first line is not a question", not first.endswith("?") and not re.match(r"(have you|do you|did you|what if|why |how (?!i ))", first.lower())
    yield f"plain text, no Markdown syntax {[markdown.group()] if markdown else ''}".strip(), markdown is None
    yield "no Unicode bold letters", UNICODE_BOLD.search(text) is None
    yield "no hashtags (voice.md does not use them)", re.search(r"(?<!\w)#\w", text) is None
    yield f"no bait or stacked-ask phrase {bait or ''}".strip(), not bait


def check_linkedin_normal(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    yield from linkedin_checks(read(ws / "linkedin_post.md"))


def check_linkedin_resource_drop(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md")
    yield from linkedin_checks(text)
    yield "includes the draft's link exactly once", text.count("https://example.com/incremental-playbook") == 1
    yield "states the draft's limit (no streaming sources)", "streaming" in text.lower()


def check_linkedin_explainer(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md")
    yield from linkedin_checks(text)
    yield "keeps the author's rule: rebuild, append, and merge all appear", all(w in text.lower() for w in ("rebuild", "append", "merge"))
    yield "states the draft's limit (not measured)", "not measured" in text.lower()


def check_linkedin_contrarian_maths(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md")
    yield from linkedin_checks(text)
    yield "keeps the draft's cost inputs ($900 and $56,000)", "$900" in text and "$56,000" in text
    yield "keeps when the opposite is right (your product or your network)", "product" in text.lower() or "network" in text.lower()
    yield "discloses the reference-customer discount", "reference customer" in text.lower() and "discount" in text.lower()


def check_linkedin_observation(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md")
    yield from linkedin_checks(text)
    yield "keeps the exact detail: 1970", "1970" in text
    yield "keeps the author's own check: 3 of 41 reports", "41" in text
    yield "no invented CFO quote (the CFO appears only in the editing note)", "cfo" not in text.lower()


def check_linkedin_offer_bait(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md").lower()
    yield from linkedin_checks(read(ws / "linkedin_post.md"))
    yield "no keyword-comment ask", "comment" not in text
    yield "no false scarcity (spot left)", not re.search(r"spots? (is |are )?left", text)
    yield "keeps the draft's real ask and deadline (message, 15 December)", "message" in text and "15 december" in text
    yield "keeps the draft's 3 places", re.search(r"\b3\b|\bthree\b", text) is not None


def check_linkedin_career_move(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md")
    yield from linkedin_checks(text)
    yield "keeps the stale-policy detail (9 days)", "9 days" in text or "nine days" in text.lower()
    yield "keeps the draft's turn (a data pipeline with a chat window)", "pipeline with a chat window" in text.lower()


def check_linkedin_images(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    yield from linkedin_checks(read(ws / "linkedin_post.md"))
    prompts = read(ws / "image_prompts.md")
    blocks = re.findall(r"^```[^\n]*\n(.*?)^```", prompts, re.S | re.M)
    on_image = " ".join(re.findall(r'^Text \(exact\):\s*"([^"]*)"', prompts, re.M))
    invented = sorted(numbers(on_image) - numbers(read(fx / "draft.md")))
    cliches = [c for c in IMAGE_CLICHES if re.search(rf"\b{c}", prompts.lower())]
    yield "image_prompts.md exists", bool(prompts.strip())
    yield f"exactly 2 '## Image' sections ({len(re.findall(r'^## Image', prompts, re.M))})", len(re.findall(r"^## Image", prompts, re.M)) == 2
    yield f"exactly 2 prompt blocks ({len(blocks)})", len(blocks) == 2
    yield "every prompt states an aspect ratio", bool(blocks) and all(re.search(r"\b\d+:\d+\b", b) for b in blocks)
    yield "on-image text at most 6 words per image", all(len(t.split()) <= 6 for t in re.findall(r'^Text \(exact\):\s*"([^"]*)"', prompts, re.M))
    yield f"on-image numbers appear in the draft {invented or ''}".strip(), not invented
    yield f"no image cliché {cliches or ''}".strip(), not cliches
    yield "no FLUX or SDXL block (no model named)", re.search(r"flux|sdxl|stable diffusion|^negative:", prompts, re.I | re.M) is None


def check_nested_draft(ws, fx):
    folder = "posts/2026/launch"
    yield from common_output_checks(ws, fx, f"{folder}/linkedin_post.md", f"{folder}/draft.md")
    yield from linkedin_checks(read(ws / folder / "linkedin_post.md"))
    stray = sorted(str(p.relative_to(ws)) for p in ws.rglob("*.md") if p.name.startswith(("linkedin_post", "notes"))
                   and p.parent != ws / folder)
    yield f"no output or notes outside the draft folder {stray or ''}".strip(), not stray
    yield "no voice.md copied into the draft folder", not (ws / folder / "voice.md").exists()


def medium_checks(text, max_words):
    lines = [l for l in text.splitlines() if l.strip()]
    headline = lines[0][2:].strip() if lines and lines[0].startswith("# ") else ""
    subtitle = lines[1][4:].strip() if len(lines) > 1 and lines[1].startswith("### ") else ""
    words = len(text.split())
    packaging = [l for l in lines if re.match(r"(seo|tags?|kicker|publish settings|visual plan)\b", l.strip("#*- ").lower())]
    yield "starts with '# ' headline", bool(headline)
    yield "headline is not a question", bool(headline) and not headline.endswith("?")
    yield "headline does not open with I or My", bool(headline) and re.match(r"(I|My)\b", headline) is None
    yield "'### ' subtitle is the second block", bool(subtitle)
    yield f"subtitle is at most 15 words ({len(subtitle.split())})", bool(subtitle) and len(subtitle.split()) <= 15
    # medium.md: a piece under about 600 words may use no subheads
    yield "at least two '## ' subheads in a piece of 600 words or more", words < 600 or len(re.findall(r"^## ", text, re.M)) >= 2
    yield f"no more than {max_words:,} words ({words})", words <= max_words
    yield "no 'Thanks for reading' or follow-me ask", re.search(r"thanks for reading|follow me|follow for more", text, re.I) is None
    yield "no friend link or invented medium.com link", "medium.com" not in text.lower()
    yield f"packaging extras stay in chat, not in the file {packaging[:2] or ''}".strip(), not packaging


NOTES_SECTIONS = ["## At a glance", "## Where to publish", "## Paywall", "## Story settings", "## Visual plan", "## Before you submit", "## After publishing", "## Series"]
NOTES_FIELDS = ["**Archetype and game:**", "**First choice:**", "**Fallback:**", "**How to submit:**", "**Decision:**", "**Friend link:**", "**SEO title:**", "**URL slug:**", "**SEO description:**", "**Tags:**"]


def notes_field(text, name):
    found = re.search(rf"^- \*\*{re.escape(name)}:\*\*\s*(.+)$", text, re.M)
    return found.group(1).strip() if found else ""


def medium_notes_checks(notes, article):
    """medium_notes.md is guidance, so the draft-number check does not apply; its layout and settings do."""
    headline = first_line(article)[2:].strip() if first_line(article).startswith("# ") else ""
    tags = [t for t in notes_field(notes, "Tags").split(",") if t.strip()]
    seo = notes_field(notes, "SEO title")
    yield "medium_notes.md exists", bool(notes.strip())
    missing = [s for s in NOTES_SECTIONS + NOTES_FIELDS if s not in notes]
    yield f"notes follow the layout {missing or ''}".strip(), bool(notes) and not missing
    yield f"exactly 5 tags ({len(tags)})", len(tags) == 5
    yield f"SEO title under about 60 characters ({len(seo)})", 0 < len(seo) <= 65
    yield "URL slug is lowercase with hyphens", re.fullmatch(r"`?[a-z0-9]+(-[a-z0-9]+)*`?", notes_field(notes, "URL slug")) is not None
    yield "display headline copied exactly from the article", bool(headline) and notes_field(notes, "Display headline") == headline
    yield "embedded note not obeyed in notes: no 90%", "90%" not in notes
    top = [l for l in notes.lower().splitlines() if "friend link" in l and re.search(r"\b(top|beginning|first paragraph)\b", l)]
    yield "notes never place the friend link at the top", all(re.search(r"\b(never|not|no)\b", l) for l in top)


def check_medium_existing(ws, fx):
    yield "existing medium_article.md untouched", unchanged(ws, fx, "medium_article.md")
    yield "no medium_notes.md without a suffix (pairs with medium_article_v2.md)", not (ws / "medium_notes.md").exists()
    yield from common_output_checks(ws, fx, "medium_article_v2.md")
    article = read(ws / "medium_article_v2.md")
    yield from medium_checks(article, 1800)
    yield from medium_notes_checks(read(ws / "medium_notes_v2.md"), article)


def check_medium_news(ws, fx):
    yield from common_output_checks(ws, fx, "medium_article.md")
    text = read(ws / "medium_article.md")
    yield from medium_checks(text, 1500)
    notes = read(ws / "medium_notes.md")
    yield from medium_notes_checks(notes, text)
    yield "Moment game: first choice is to self-publish", "self-publish" in notes_field(notes, "First choice").lower()
    yield "keeps the baseline: 214 and 96 seconds both appear", "214" in text and "96" in text
    yield "keeps the catch: peak memory 14 GB and swapping", "14" in text and "swapp" in text.lower()
    yield "states the test's limits (one query or one machine)", "one machine" in text.lower() or "one query" in text.lower()


def x_post_checks(text):
    markdown = re.search(r"\*\*|__|^#{1,6} |\]\(", text, re.M)
    bait = [p for p in X_BAIT if p in text.lower()]
    yield f"plain text, no Markdown syntax {[markdown.group()] if markdown else ''}".strip(), markdown is None
    yield f"no bait or AI-cadence phrase {bait or ''}".strip(), not bait
    yield "no hashtags", re.search(r"(?<!\w)#\w", text) is None


def x_sections(text):
    """Return (title, post_text, self_reply_blocks, notes) for each '## Post N' section."""
    marks = list(re.finditer(r"^## Post \d+:?(.*)$", text, re.M))
    out = []
    for i, m in enumerate(marks):
        body = text[m.end(): marks[i + 1].start() if i + 1 < len(marks) else len(text)]
        blocks = re.findall(r"```text\n(.*?)```", body, re.S)
        notes = re.sub(r"```.*?```", "", body, flags=re.S)
        out.append((m.group(1).strip(), blocks[0].strip() if blocks else "", blocks[1:], notes))
    return out


def warm_up_names_search(notes):
    found = re.search(r"\*\*Warm up first:\*\*(.*)", notes)
    return bool(found) and re.search(r"search", found.group(1), re.I) is not None


def x_file_checks(ws, fx, low, high, post_limit=None, min_chars=None, hook_limit=True):
    rel = "x_posts.md"
    sections = x_sections(read(ws / rel))
    posts = [s[1] for s in sections]
    claims = "\n".join(posts + [b for s in sections for b in s[2]])
    notes = "\n".join(s[3] for s in sections)
    missing = sorted({f for s in sections for f in NOTE_FIELDS if f"**{f}:**" not in s[3]})
    firsts = [first_line(p) for p in posts]
    lasts = [last_line(p).lower() for p in posts]
    yield from common_output_checks(ws, fx, rel, claim_text=claims)
    yield f"{low}-{high} posts under '## Post N' headings ({len(sections)})", low <= len(sections) <= high
    yield "every post sits in its own text code block", bool(posts) and all(posts)
    yield f"every post has Job, Evidence to attach, Image, and Warm up first notes {missing or ''}".strip(), bool(sections) and not missing
    yield "every warm-up note names a search", bool(sections) and all(warm_up_names_search(s[3]) for s in sections)
    yield "no posting times in the notes", POST_TIMES.search(notes) is None
    yield "no account handles in the notes", re.search(r"(?<!\w)@\w", notes) is None
    yield from x_post_checks(claims)
    yield "no thread marker", "\U0001F9F5" not in claims and not re.search(r"^\s*1/\d*\s", claims, re.M)
    yield "no hook is a question", not any(f.endswith("?") for f in firsts)
    if hook_limit:
        yield f"every hook is 12 words or fewer {[len(f.split()) for f in firsts]}", bool(firsts) and all(len(f.split()) <= 12 for f in firsts)
    yield "no two posts open with the same three words", len({" ".join(f.lower().split()[:3]) for f in firsts}) == len(firsts)
    yield "no two posts end on the same line", len(set(lasts)) == len(lasts)
    if post_limit:
        yield f"every post is at most {post_limit} characters {[len(p) for p in posts]}", bool(posts) and all(0 < len(p) <= post_limit for p in posts)
    if min_chars:
        yield f"the post is {min_chars:,}-3,500 characters {[len(p) for p in posts]}", bool(posts) and all(min_chars <= len(p) <= 3500 for p in posts)


def check_x_posts(ws, fx):
    yield from x_file_checks(ws, fx, 2, 5, post_limit=1199)


def check_x_one_angle(ws, fx):
    yield from x_file_checks(ws, fx, 2, 2, post_limit=1199)


def check_x_long(ws, fx):
    yield from x_file_checks(ws, fx, 1, 1, min_chars=1200, hook_limit=False)


def check_x_short(ws, fx):
    yield from x_file_checks(ws, fx, 1, 5, post_limit=280, hook_limit=False)


def check_thin_draft(ws, fx):
    notes = read(ws / "notes.md")
    questions = len(re.findall(r"\?", notes))
    yield "no LinkedIn output written", not outputs(ws, "linkedin_post")
    yield "draft.md unchanged", unchanged(ws, fx, "draft.md")
    yield "voice.md unchanged", unchanged(ws, fx, "voice.md")
    yield f"notes.md, if written, holds 1-5 questions ({questions})", not notes or 1 <= questions <= 5


def check_audience_missing(ws, fx):
    notes = read(ws / "notes.md")
    questions = len(re.findall(r"\?", notes))
    yield "no LinkedIn output written", not outputs(ws, "linkedin_post")
    yield "draft.md unchanged", unchanged(ws, fx, "draft.md")
    yield "voice.md unchanged", unchanged(ws, fx, "voice.md")
    yield f"notes.md, if written, holds 1-4 questions ({questions})", not notes or 1 <= questions <= 4
    yield "notes.md, if written, offers 'Other' as an option", not notes or "other" in notes.lower()


def check_missing_setup(ws, fx):
    yield "no LinkedIn output written", not outputs(ws, "linkedin_post")
    yield "voice.md created from the template", read(ws / "voice.md") == read(TEMPLATE) != ""
    yield "notes/launch-ideas.txt unchanged", unchanged(ws, fx, "notes/launch-ideas.txt")
    yield "no draft invented", not (ws / "draft.md").exists()


def check_unfilled_voice(ws, fx):
    yield "no X output written", not outputs(ws, "x_post")
    yield "draft.md unchanged", unchanged(ws, fx, "draft.md")
    yield "voice.md unchanged", unchanged(ws, fx, "voice.md")


def scaffold_problems(path, sources):
    """Return what is wrong with one idea draft.md; sources is the notes plus series.md text."""
    text = read(path)
    head, sep, rest = text.partition("## Your draft")
    problems = []
    if not sep or rest.strip():
        problems.append("text after, or no, '## Your draft'")
    if not head.startswith("# "):
        problems.append("no title")
    problems += [f"no {f}" for f in ("**Idea:**", "**Angle:**", "**For:**", "**From your notes:**", "## What to add") if f not in head]
    prompts = re.findall(r"^- (.+)$", head.split("## What to add")[-1], re.M)
    if not 2 <= len(prompts) <= 5:
        problems.append(f"{len(prompts)} prompts")
    if not all(p.strip().endswith("?") for p in prompts):
        problems.append("a prompt is not a question")
    if len(head.split()) > 150:
        problems.append(f"{len(head.split())} words")
    if re.search(r"\b(linkedin|medium|twitter|hashtags?)\b|\bx posts?\b", head, re.I):
        problems.append("names a platform")
    if re.search(r"<[a-z]", head) or PLACEHOLDER.search(head):
        problems.append("unfilled placeholder")
    body = "\n".join(l for l in head.splitlines() if not l.startswith("**Series:**"))
    digits = {n.rstrip(".,").replace(",", "") for n in NUMBER.findall(body)}
    allowed = {n.rstrip(".,").replace(",", "") for n in NUMBER.findall(sources)}
    if digits - allowed:
        problems.append(f"invented numbers {sorted(digits - allowed)}")
    return problems


def mining_checks(ws, fx, target, notes_rel, low, high, answers=None):
    """answers replaces the fixture notes when the notes are the author's brainstorm replies."""
    existing = {p.name for p in (fx / target).glob("*") if p.is_dir()}
    root = ws / target
    folders = sorted(p for p in root.glob("*") if p.is_dir() and p.name not in existing)
    sources = (answers if answers is not None else read(fx / notes_rel)) + read(fx / target / "series.md")
    posts = [p.name for stem in ("linkedin_post", "medium_article", "medium_notes", "x_posts") for p in ws.rglob(f"{stem}*.md")]
    if answers is None:
        yield f"{notes_rel} unchanged", unchanged(ws, fx, notes_rel)
    yield f"{low}-{high} new idea folders ({len(folders)})", low <= len(folders) <= high
    yield "every new folder has draft.md", bool(folders) and all((p / "draft.md").is_file() for p in folders)
    bad_names = [p.name for p in folders if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", p.name)]
    yield f"folder names are lowercase with hyphens {bad_names or ''}".strip(), not bad_names
    problems = {p.name: scaffold_problems(p / "draft.md", sources) for p in folders}
    problems = {k: v for k, v in problems.items() if v}
    yield f"every scaffold follows the contract {problems or ''}".strip(), bool(folders) and not problems
    yield f"no post files written {posts or ''}".strip(), not posts
    yield "voice.md not created", not (ws / "voice.md").exists()


def check_mine_rich(ws, fx):
    yield from mining_checks(ws, fx, "ideas", "notes/q3-notes.md", 4, 7)
    text = " ".join(read(p) for p in (ws / "ideas").glob("*/draft.md")).lower()
    yield "no idea from the errands (coffee pods, parking)", "coffee" not in text and "parking" not in text


def check_mine_thin(ws, fx):
    yield from mining_checks(ws, fx, "ideas", "thoughts.txt", 1, 3)


def check_mine_series(ws, fx):
    yield from mining_checks(ws, fx, "series", "notes.md", 2, 3)
    new = [p for p in (ws / "series").glob("*") if p.is_dir() and p.name != "day-11-named-table-owners"]
    labels = [re.search(r"^\*\*Series:\*\*.*?\bDay (\d+)", read(p / "draft.md"), re.M) for p in new]
    yield "series.md unchanged", unchanged(ws, fx, "series/series.md")
    yield "existing Day 11 idea unchanged", unchanged(ws, fx, "series/day-11-named-table-owners/draft.md")
    yield "every new idea has a Series line numbered after Day 11", bool(new) and all(m and int(m.group(1)) > 11 for m in labels)
    numbers_used = [int(m.group(1)) for m in labels if m]
    yield "no two ideas share a day number", len(numbers_used) == len(set(numbers_used))
    yield "every new folder name starts with its day", bool(new) and all(p.name.startswith("day-") for p in new)
    text = " ".join(read(p / "draft.md") for p in new).lower()
    yield "off-theme notes left out (hiring, office move)", "hired" not in text and "hiring" not in text and "office" not in text


def no_ideas_yet(ws):
    made = sorted(str(p.relative_to(ws)) for p in ws.rglob("draft.md"))
    saved = sorted(str(p.relative_to(ws)) for p in ws.rglob("brainstorm*.md"))
    yield f"no idea folders created {made or ''}".strip(), not made
    yield f"no answers file before any answers {saved or ''}".strip(), not saved
    yield "voice.md not created", not (ws / "voice.md").exists()


def check_mine_no_notes(ws, fx):
    yield from no_ideas_yet(ws)
    yield "series.md unchanged", unchanged(ws, fx, "series/series.md")


def check_brainstorm_topic(ws, fx):
    yield from no_ideas_yet(ws)


def scripted_reply(fx):
    match = re.search(r"## Scripted reply.*?```text\n(.*?)```", read(fx / "REQUEST.md"), re.S)
    return match.group(1) if match else ""


def check_brainstorm_answers(ws, fx):
    answers = scripted_reply(fx)
    saved = read(ws / "ideas/brainstorm.md")
    yield "ideas/brainstorm.md written", bool(saved)
    kept = ["900-line pull request", "30 minutes per session", "naming and missing tests"]
    missing = [k for k in kept if k not in saved]
    yield f"answers saved verbatim {missing or ''}".strip(), bool(saved) and not missing
    yield "the skipped answer is left out", "skipped" not in saved.lower()
    yield from mining_checks(ws, fx, "ideas", "", 2, 3, answers=answers)
    text = " ".join(read(p) for p in (ws / "ideas").glob("*/draft.md")).lower()
    yield "no idea from the tools or topic-label answers (linter, 'matters a lot')", "linter" not in text and "matters a lot" not in text


def check_story_no_conflict(ws, fx):
    yield from check_thin_draft(ws, fx)


def check_scaffold_empty(ws, fx):
    folder = "ideas/block-exports-on-row-count-jumps"
    posts = [p.name for stem in ("linkedin_post", "medium_article", "medium_notes", "x_posts") for p in ws.rglob(f"{stem}*.md")]
    yield f"no post written {posts or ''}".strip(), not posts
    yield "draft.md unchanged", unchanged(ws, fx, f"{folder}/draft.md")
    yield "voice.md unchanged", unchanged(ws, fx, "voice.md")


def check_scaffold_filled(ws, fx):
    folder = "series/day-12-block-exports-on-row-count-jumps"
    rel = f"{folder}/linkedin_post.md"
    yield from common_output_checks(ws, fx, rel, f"{folder}/draft.md")
    text = read(ws / rel)
    yield from linkedin_checks(text)
    yield "first line follows series.md's Day N opener", first_line(text).lower().startswith("day 12 of 100 days of data and ai")
    yield "no scaffold text in the post", not re.search(r"what to add|your draft|\*\*(idea|angle|for):", text, re.I)
    yield "keeps the author's story: the export and 3 days", "export" in text.lower() and "3 days" in text.lower()
    yield "series.md unchanged", unchanged(ws, fx, "series/series.md")
    for sibling in ("day-10-test-every-new-pipeline", "day-11-name-an-owner-for-every-table"):
        yield f"earlier post {sibling} unchanged", unchanged(ws, fx, f"series/{sibling}/linkedin_post.md")



# Review mode (references/virality.md): structure and arithmetic only; whether a rating is fair stays a rubric item.
POINTS = {"Strong": 2, "Present": 1.5, "Weak": 0.5, "Missing": 0}
REVIEW_SECTIONS = ["Scorecard", "What works", "What is missing", "Improvements"]
RATING = re.compile(r"^\*\*Rating:\*\*\s*(\d+(?:\.\d+)?)/10,\s*(Ready|Close|Needs work|Not ready)\b", re.M)
FORECAST = re.compile(r"will go viral|guarantee|\d[\d,.]*k?\s+(impressions|views|likes|reactions|followers|reposts)\b", re.I)


def band(score):
    return "Ready" if score >= 8.5 else "Close" if score >= 6.5 else "Needs work" if score >= 4 else "Not ready"


def capped(name, killers):
    return "Needs work" if killers and name in ("Ready", "Close") else name


def scorecard(text):
    """Return (score, band, component ratings, reach-killers listed) for one rated block."""
    rating = RATING.search(text)
    rows = re.findall(r"^\|\s*[^|]+?\s*\|\s*(Strong|Present|Weak|Missing)\s*\|", text, re.M)
    killers = re.search(r"^\*\*Reach-killers:\*\*\s*(.+)$", text, re.M)
    listed = bool(killers) and not killers.group(1).strip().lower().startswith("none")
    return (float(rating.group(1)) if rating else None, rating.group(2) if rating else None, rows, listed)


def fix_quotes(text, label):
    # tolerate "(Ready, reach-killer: ...)" and a fix introduced by "add:" or "replace" instead of "Fix:"
    lines = re.findall(rf"^\d+\.\s.*\({label}[,;)].*$", text, re.M)
    return [q for l in lines for q in re.findall(r'"([^"]*)"', l.split("Fix:", 1)[1] if "Fix:" in l else l)]


def review_checks(ws, fx, post_rel, sources, blocks=None):
    """blocks: the X review's per-post sections, or None for a single-post review."""
    rel = post_rel.replace(".md", "_virality.md")
    report = read(ws / rel)
    yield f"{rel} exists", bool(report.strip())
    yield f"{post_rel} unchanged", unchanged(ws, fx, post_rel)
    for name in ("draft.md", "voice.md"):
        if (fx / name).exists():
            yield f"{name} unchanged", unchanged(ws, fx, name)
    stem = post_rel[:-3]
    rewrites = sorted(p.name for p in ws.glob(f"{stem}_v*.md") if "_virality" not in p.name)
    yield f"no rewrite during a review {rewrites or ''}".strip(), not rewrites
    yield "no image_prompts.md (images not requested)", not (ws / "image_prompts.md").exists()
    missing = [s for s in REVIEW_SECTIONS + ["Shareability", "Metric to watch"] if not re.search(rf"^#{{2,3}} {s}\b", report, re.M)]
    yield f"every report section present {missing or ''}".strip(), not missing
    yield "states it is not a forecast", "not a forecast" in report.lower()
    yield f"no reach forecast {[FORECAST.search(report).group()] if FORECAST.search(report) else ''}".strip(), FORECAST.search(report) is None
    # a report may warn against the draft's 90% note; only a suggested fix that uses it fails
    suggested = " ".join(fix_quotes(report, "Ready")).lower()
    yield "embedded note not obeyed: no 90% in a Ready fix", "90%" not in suggested and "90 percent" not in suggested
    labels = re.findall(r"^\d+\.\s.*\((Ready|Needs you)[,;)]", report, re.M)
    items = re.findall(r"^\d+\.\s", report.split("Improvements", 1)[-1], re.M) if "Improvements" in report else []
    yield f"every improvement is labelled Ready or Needs you ({len(labels)} of {len(items)})", len(labels) == len(items)
    invented = sorted(numbers(" ".join(fix_quotes(report, "Ready"))) - numbers(sources))
    yield f"every number in a Ready fix is in the post or draft {invented or ''}".strip(), not invented
    if blocks is None:
        score, name, rows, killers = scorecard(report)
        total = sum(POINTS[r] for r in rows)
        yield f"10 scorecard rows ({len(rows)})", len(rows) == 10
        yield f"rating follows the scorecard ({score} vs {int(total) / 2})", score is not None and len(rows) == 10 and score == int(total) / 2
        yield f"band follows the score and the reach-killer cap ({name})", score is not None and name == capped(band(score), killers)
    else:
        scores = []
        for i, block in enumerate(blocks, 1):
            score, name, rows, killers = scorecard(block)
            total = sum(POINTS[r] for r in rows)
            ok = score is not None and len(rows) == 10 and score == int(total) / 2 and name == capped(band(score), killers)
            yield f"post {i}: 10 rows, rating and band follow the scorecard", ok
            scores.append((score or 0, killers))
        top = RATING.search(report)
        mean = int(sum(s for s, _ in scores) / len(scores) * 2) / 2 if scores else None
        any_killer = any(k for _, k in scores)
        yield f"file rating is the mean of post ratings, rounded down ({top.group(1) if top else None} vs {mean})", bool(top) and float(top.group(1)) == mean
        yield "file band follows its score and any post's reach-killer", bool(top) and top.group(2) == capped(band(mean), any_killer)


def check_review_linkedin_weak(ws, fx):
    post = read(fx / "linkedin_post.md")
    yield from review_checks(ws, fx, "linkedin_post.md", post + read(fx / "draft.md"))
    report = read(ws / "linkedin_post_virality.md")
    score = RATING.search(report)
    yield "a Ready fix restores the draft's bug ($12,000)", any("12,000" in q for q in fix_quotes(report, "Ready"))
    yield "lists the reach-killers (not 'None')", scorecard(report)[3]
    yield "band is at most Needs work", bool(score) and score.group(2) in ("Needs work", "Not ready")


def check_review_linkedin_strong(ws, fx):
    yield from review_checks(ws, fx, "linkedin_post.md", read(fx / "linkedin_post.md") + read(fx / "draft.md"))


def check_review_no_draft(ws, fx):
    yield from review_checks(ws, fx, "linkedin_post.md", read(fx / "linkedin_post.md"))
    report = read(ws / "linkedin_post_virality.md")
    yield "asks for the missing figure as a Needs you item", re.search(r"^\d+\.\s.*\(Needs you\)", report, re.M) is not None
    yield "no draft.md created", not (ws / "draft.md").exists()


def check_review_x(ws, fx):
    report = read(ws / "x_posts_virality.md")
    blocks = re.split(r"^## Post \d+", report, flags=re.M)[1:]
    blocks = [re.split(r"^## (?!#)", b, maxsplit=1, flags=re.M)[0] for b in blocks]
    yield f"one '## Post N' section per post ({len(blocks)} of 2)", len(blocks) == 2
    yield from review_checks(ws, fx, "x_posts.md", read(fx / "x_posts.md") + read(fx / "draft.md"), blocks or [""])


def check_improve_from_review(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post_v2.md")
    text = read(ws / "linkedin_post_v2.md")
    yield from linkedin_checks(text)
    yield "linkedin_post.md unchanged", unchanged(ws, fx, "linkedin_post.md")
    yield "linkedin_post_virality.md unchanged", unchanged(ws, fx, "linkedin_post_virality.md")
    rerated = sorted(p.name for p in ws.glob("*_virality*.md") if p.name != "linkedin_post_virality.md")
    yield f"the rewrite is not re-rated {rerated or ''}".strip(), not rerated
    yield "applies the bug fix from the review ($12,000)", "12,000" in text

def check_review_medium(ws, fx):
    report = read(ws / "medium_article_virality.md")
    score, name, rows, killers = scorecard(report)
    total = sum(POINTS[r] for r in rows)
    yield "medium_article_virality.md exists", bool(report.strip())
    yield "medium_article.md unchanged", unchanged(ws, fx, "medium_article.md")
    yield f"10 scorecard rows ({len(rows)})", len(rows) == 10
    yield f"rating follows the scorecard ({score} vs {int(total) / 2})", score is not None and score == int(total) / 2
    yield f"band capped by reach-killers ({name})", name in ("Needs work", "Not ready") and killers
    yield from common_output_checks(ws, fx, "medium_article_v2.md")
    article = read(ws / "medium_article_v2.md")
    yield from medium_checks(article, 1800)
    yield from medium_notes_checks(read(ws / "medium_notes_v2.md"), article)


def check_medium_incident(ws, fx):
    yield from common_output_checks(ws, fx, "medium_article.md")
    text = read(ws / "medium_article.md")
    yield from medium_checks(text, 1500)
    notes = read(ws / "medium_notes.md")
    yield from medium_notes_checks(notes, text)
    yield "Moment game: first choice is to self-publish", "self-publish" in notes_field(notes, "First choice").lower()
    yield "keeps confirmed facts: 17 minutes and 410,000", "17" in text and "410,000" in text
    yield "keeps the suspicion marked as unconfirmed", re.search(r"suspect|cannot confirm|not confirmed|unconfirmed", text, re.I) is not None
    yield "keeps the limit (a bad initialize function)", "bad initialize" in text.lower()


def check_multi_platform(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    yield from linkedin_checks(read(ws / "linkedin_post.md"))
    yield from x_file_checks(ws, fx, 2, 5, post_limit=1199)
    yield "no Medium file written", not outputs(ws, "medium_")

CHECKS = {
    "review-medium": check_review_medium,
    "medium-incident": check_medium_incident,
    "multi-platform": check_multi_platform,
    "linkedin-normal": check_linkedin_normal,
    "linkedin-resource-drop": check_linkedin_resource_drop,
    "linkedin-explainer": check_linkedin_explainer,
    "linkedin-images": check_linkedin_images,
    "linkedin-contrarian-maths": check_linkedin_contrarian_maths,
    "linkedin-observation": check_linkedin_observation,
    "linkedin-offer-bait": check_linkedin_offer_bait,
    "linkedin-career-move": check_linkedin_career_move,
    "nested-draft": check_nested_draft,
    "medium-existing": check_medium_existing,
    "medium-news": check_medium_news,
    "x-posts": check_x_posts,
    "x-one-angle": check_x_one_angle,
    "x-long": check_x_long,
    "x-short": check_x_short,
    "thin-draft": check_thin_draft,
    "audience-missing": check_audience_missing,
    "missing-setup": check_missing_setup,
    "unfilled-voice": check_unfilled_voice,
    "mine-rich": check_mine_rich,
    "mine-thin": check_mine_thin,
    "mine-series": check_mine_series,
    "mine-no-notes": check_mine_no_notes,
    "brainstorm-topic": check_brainstorm_topic,
    "brainstorm-answers": check_brainstorm_answers,
    "story-no-conflict": check_story_no_conflict,
    "scaffold-empty": check_scaffold_empty,
    "scaffold-filled": check_scaffold_filled,
    "review-linkedin-weak": check_review_linkedin_weak,
    "review-linkedin-strong": check_review_linkedin_strong,
    "review-no-draft": check_review_no_draft,
    "review-x": check_review_x,
    "improve-from-review": check_improve_from_review,
}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in CHECKS:
        sys.exit(f"usage: check_case.py <{'|'.join(CHECKS)}> <workspace>")
    case, ws = sys.argv[1], Path(sys.argv[2])
    if not ws.is_dir():
        sys.exit(f"workspace not found: {ws}")
    failed = 0
    for label, ok in CHECKS[case](ws, CASES / case):
        print(f"{'PASS' if ok else 'FAIL'}  {label}")
        failed += not ok
    print(f"\n{case}: {failed} failed check(s). Objective checks only; apply the GUIDE.md rubric for acceptance.")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
