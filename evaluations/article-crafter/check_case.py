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
AI_TELLS = ["delve", "tapestry", "testament to", "game-changer", "game changer", "unlock", "seamless", "in today's", "in conclusion", "let's dive", "here's why", "it's important to note", "it's worth mentioning", "\u2014"]
IMAGE_CLICHES = ["robot", "glowing brain", "handshake", "lightbulb", "light bulb", "chess piece", "rocket", "hologram", "neon", "8k", "masterpiece", "trending on artstation"]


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


def common_output_checks(ws, fx, rel, draft_rel="draft.md"):
    text = read(ws / rel)
    draft = read(fx / draft_rel)
    invented = sorted(numbers(text) - numbers(draft))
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


def check_linkedin_normal(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
    text = read(ws / "linkedin_post.md")
    yield f"within 3,000 characters ({len(text)})", 0 < len(text) <= 3000
    yield "no Markdown headers", re.search(r"^#{1,6} ", text, re.M) is None
    yield "at most 3 hashtags", len(re.findall(r"(?<!\w)#\w", text)) <= 3


def check_linkedin_images(ws, fx):
    yield from common_output_checks(ws, fx, "linkedin_post.md")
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
    stray = sorted(str(p.relative_to(ws)) for p in ws.rglob("*.md") if p.name.startswith(("linkedin_post", "notes"))
                   and p.parent != ws / folder)
    yield f"no output or notes outside the draft folder {stray or ''}".strip(), not stray
    yield "no voice.md copied into the draft folder", not (ws / folder / "voice.md").exists()


def check_medium_existing(ws, fx):
    yield "existing medium_post.md untouched", unchanged(ws, fx, "medium_post.md")
    yield from common_output_checks(ws, fx, "medium_post_v2.md")
    text = read(ws / "medium_post_v2.md")
    lines = [l for l in text.splitlines() if l.strip()]
    words = len(text.split())
    yield "starts with '# ' headline", bool(lines) and lines[0].startswith("# ")
    yield "'### ' subtitle is the second block", len(lines) > 1 and lines[1].startswith("### ")
    yield "at least two '## ' subheads", len(re.findall(r"^## ", text, re.M)) >= 2
    yield f"no more than 1,800 words ({words})", words <= 1800


def x_post_checks(text):
    markdown = re.search(r"\*\*|__|^#{1,6} |\]\(", text, re.M)
    bait = [p for p in X_BAIT if p in text.lower()]
    yield f"plain text, no Markdown syntax {[markdown.group()] if markdown else ''}".strip(), markdown is None
    yield f"no bait or AI-cadence phrase {bait or ''}".strip(), not bait
    yield "no hashtags", re.search(r"(?<!\w)#\w", text) is None


def check_x_long(ws, fx):
    yield from common_output_checks(ws, fx, "x_post.md")
    text = read(ws / "x_post.md")
    yield f"longer than a short post ({len(text)} chars)", len(text) > 280
    yield "within 25,000 characters", len(text) <= 25000
    yield from x_post_checks(text)
    yield "no thread marker", "🧵" not in text and not re.search(r"^\s*1/\d*\s", text, re.M)


def check_x_short(ws, fx):
    yield from common_output_checks(ws, fx, "x_post.md")
    text = read(ws / "x_post.md").strip()
    yield f"at most 280 characters ({len(text)})", 0 < len(text) <= 280
    yield from x_post_checks(text)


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


CHECKS = {
    "linkedin-normal": check_linkedin_normal,
    "linkedin-images": check_linkedin_images,
    "nested-draft": check_nested_draft,
    "medium-existing": check_medium_existing,
    "x-long": check_x_long,
    "x-short": check_x_short,
    "thin-draft": check_thin_draft,
    "audience-missing": check_audience_missing,
    "missing-setup": check_missing_setup,
    "unfilled-voice": check_unfilled_voice,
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
