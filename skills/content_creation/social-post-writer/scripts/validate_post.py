#!/usr/bin/env python3
"""Deterministic validator for LinkedIn posts, X posts/threads, and Medium articles.

Validates length limits, fold previews, anti-slop patterns, unresolved
placeholders, and hashtag/structure rules for the chosen platform profile.
Standard library only.

Usage:
    uv run scripts/validate_post.py --platform linkedin --file post.txt
    uv run scripts/validate_post.py --platform x --file thread.txt          # Premium (default)
    uv run scripts/validate_post.py --platform x --x-tier free --text "..."
    uv run scripts/validate_post.py --platform medium --file article.md
    cat post.txt | uv run scripts/validate_post.py --platform linkedin

Input conventions:
    X thread: posts separated by a line containing only `---`.
    Medium:   Markdown; first `# ` line is the title, next non-empty line is the subtitle.

Exit codes:
    0: All checks passed (or only non-fatal warnings)
    1: Fatal check failed (over a length limit, unreplaced [HOOK]/[TITLE]/[SUBTITLE], or missing input)
    2: Invalid arguments (argparse)
"""

import argparse
import json
import math
import re
import sys

PROFILES = {
    "linkedin": {
        "label": "LinkedIn Post",
        "max_chars": 3000,
        "fold_chars": 140,
        "max_hashtags": 3,
        "counting": "plain",
        "unit": "post",
    },
    "x": {
        "label": "X Post/Thread",
        "max_chars": {"premium": 25000, "free": 280},
        "fold_chars": 280,
        "max_hashtags": 2,
        "counting": "x_weighted",
        "unit": "thread",
    },
    "medium": {
        "label": "Medium Article",
        "max_chars": None,
        "fold_chars": None,
        "max_hashtags": 0,
        "counting": "words",
        "unit": "article",
        "max_title_chars": 60,
        "min_sections": 2,
        "word_range": (600, 3000),
        "words_per_minute": 265,
    },
}

ANTI_SLOP_PATTERNS = [
    (r"(?i)\bit\'?s not (?:just )?about\b.*?\bit\'?s about\b", "Negation pivot ('It's not about X, it's about Y')"),
    (r"(?i)\bit\'?s not [^,\n]+,\s*it\'?s [^,\n]+", "Negation pivot ('It's not X, it's Y')"),
    (r"(?i)\bhere\'?s the thing\b", "Announcer phrase ('Here's the thing')"),
    (r"(?i)\blet that sink in\b", "Announcer phrase ('Let that sink in')"),
    (r"(?i)\bread that again\b", "Announcer phrase ('Read that again')"),
    (r"(?i)\bthe future belongs to\b", "Generic closer ('The future belongs to...')"),
    (r"(?i)\b(?:faster|smarter|better)\b.*?\b(?:faster|smarter|better)\b", "Empty triad buzzwords"),
    (r"(?i)\b(?:delve|tapestry|game-changer|testament to)\b", "Inflated vocabulary / AI tell"),
    (r"(?i)\b(?:agree\?|comment (?:yes|below)|like if)\b", "Engagement bait"),
]

EXTRA_SLOP_PATTERNS = {
    "linkedin": [],
    "x": [
        (r"(?im)\A\s*(?:a\s+)?thread\b|🧵", "Thread announcer ('A thread 🧵')"),
        (r"(?i)\b(?:bookmark|save) this\b", "Bookmark bait ('Bookmark this')"),
        (r"(?i)\bfollow (?:me|@\w+) for\b", "Follow bait ('Follow me for more')"),
        (r"(?i)\b(?:rt|retweet|repost) if\b", "Engagement bait ('RT if')"),
    ],
    "medium": [
        (r"(?i)\bin today\'?s (?:fast-paced|digital|modern) world\b", "Throat-clearing intro ('In today's fast-paced world')"),
        (r"(?i)\bhave you ever wondered\b", "Throat-clearing intro ('Have you ever wondered')"),
        (r"(?i)\bin conclusion\b", "Summary-of-summary conclusion ('In conclusion')"),
        (r"(?im)^##\s+(?:introduction|background|conclusion|overview|summary)\s*$", "Label heading ('## Introduction')"),
    ],
}

URL_RE = re.compile(r"https?://\S+")
HASHTAG_RE = re.compile(r"(?:^|\s)(#[A-Za-z0-9_]+)")
THREAD_SEPARATOR_RE = re.compile(r"^\s*---\s*$", re.MULTILINE)
X_URL_WEIGHT = 23
# twitter-text v3: these code point ranges weigh 1; everything else weighs 2.
X_LIGHT_RANGES = ((0x0000, 0x10FF), (0x2000, 0x200D), (0x2010, 0x201F), (0x2032, 0x2037))
# Joiners and modifiers that are part of an emoji sequence already counted.
X_ZERO_WEIGHT = {0x200D, 0xFE0E, 0xFE0F} | set(range(0x1F3FB, 0x1F400))


def x_weighted_length(text: str) -> int:
    """Approximate X's weighted character count (twitter-text v3 rules)."""
    total = 0
    for part in URL_RE.split(text):
        for ch in part:
            cp = ord(ch)
            if cp in X_ZERO_WEIGHT:
                continue
            total += 1 if any(lo <= cp <= hi for lo, hi in X_LIGHT_RANGES) else 2
    return total + X_URL_WEIGHT * len(URL_RE.findall(text))


def extract_hook_and_fold(text: str, fold_limit: int):
    """Estimate what is visible before the fold (~fold_limit chars or ~3 lines)."""
    lines = text.strip().split("\n")
    visible_lines = []
    char_count = 0
    cutoff_reason = "character limit"

    for line in lines:
        line_len = len(line)
        # Empty line takes space and consumes vertical line allowance early
        if not line.strip():
            char_count += 20  # Line breaks visually consume vertical space
            visible_lines.append("")
            if len(visible_lines) >= 3 or char_count >= fold_limit:
                cutoff_reason = "vertical line breaks / fold"
                break
            continue

        if char_count + line_len > fold_limit:
            remaining = fold_limit - char_count
            visible_lines.append(line[:remaining] + "...")
            break
        else:
            visible_lines.append(line)
            char_count += line_len + 1
            if len(visible_lines) >= 3 or char_count >= fold_limit:
                cutoff_reason = "line count / fold"
                break

    visible_preview = "\n".join(visible_lines).strip()
    return visible_preview, cutoff_reason


def x_fold_preview(text: str, fold_limit: int) -> str:
    """First fold_limit weighted characters of an X post."""
    text = text.strip()
    if x_weighted_length(text) <= fold_limit:
        return text
    preview = ""
    for ch in text:
        if x_weighted_length(preview + ch) > fold_limit:
            break
        preview += ch
    return preview.rstrip() + "..."


def split_thread(text: str) -> list:
    return [post.strip() for post in THREAD_SEPARATOR_RE.split(text) if post.strip()]


def parse_article(text: str) -> dict:
    """Split a Medium Markdown article into title, subtitle and body."""
    lines = text.strip().split("\n")
    title, subtitle, body_start = None, None, 0
    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            body_start = i + 1
            break
    if title is not None:
        for j in range(body_start, len(lines)):
            if lines[j].strip():
                if not lines[j].startswith("#"):
                    subtitle = lines[j].strip()
                    body_start = j + 1
                break
    body = "\n".join(lines[body_start:])
    prose = re.sub(r"```.*?```", " ", body, flags=re.DOTALL)
    words = re.findall(r"[A-Za-z0-9][A-Za-z0-9'’\-]*", prose)
    sections = re.findall(r"(?m)^##\s+\S", body)
    return {"title": title, "subtitle": subtitle, "word_count": len(words), "section_count": len(sections)}


def find_slop(text: str, platform: str) -> list:
    matches = []
    for pattern, description in ANTI_SLOP_PATTERNS + EXTRA_SLOP_PATTERNS[platform]:
        if re.findall(pattern, text):
            matches.append(description)
    return matches


def validate_post(text: str, platform: str = "linkedin", x_tier: str = "premium") -> dict:
    profile = PROFILES[platform]
    hashtags = HASHTAG_RE.findall(text)
    result = {
        "platform": platform,
        "total_chars": len(text),
        "add_items": re.findall(r"\[ADD:[^\]]+\]", text, flags=re.IGNORECASE),
        "verify_items": re.findall(r"\[VERIFY:[^\]]+\]", text, flags=re.IGNORECASE),
        "unfilled_hook": bool(re.search(r"\[(?:HOOK|TITLE|SUBTITLE)\]", text, flags=re.IGNORECASE)),
        "hashtags": hashtags,
        "hashtag_count": len(hashtags),
        "hashtag_limit": profile["max_hashtags"],
        "slop_matches": find_slop(text, platform),
        "warnings": [],
        "units": [],
    }

    if platform == "linkedin":
        visible_fold, fold_reason = extract_hook_and_fold(text, profile["fold_chars"])
        result.update(
            max_chars=profile["max_chars"],
            char_limit_exceeded=len(text) > profile["max_chars"],
            visible_fold=visible_fold,
            fold_reason=fold_reason,
        )
        result["units"] = [{"index": 1, "chars": len(text), "over_limit": result["char_limit_exceeded"]}]

    elif platform == "x":
        limit = profile["max_chars"][x_tier]
        posts = split_thread(text) or [text.strip()]
        for i, post in enumerate(posts, start=1):
            weighted = x_weighted_length(post)
            result["units"].append({"index": i, "chars": weighted, "over_limit": weighted > limit})
        result.update(
            x_tier=x_tier,
            max_chars=limit,
            char_limit_exceeded=any(u["over_limit"] for u in result["units"]),
            visible_fold=x_fold_preview(posts[0], profile["fold_chars"]),
            fold_reason=f"first ~{profile['fold_chars']} weighted characters of post 1",
        )
        if len(posts) > 1 and not 4 <= len(posts) <= 12:
            result["warnings"].append(f"Thread has {len(posts)} posts (recommended: 4–12).")
        if posts[0].lstrip().startswith("@"):
            result["warnings"].append("Post 1 starts with an @mention; it may be treated as a reply.")
        if hashtags and HASHTAG_RE.search(posts[0]) and len(posts) > 1:
            result["warnings"].append("Hashtag in the hook post; move it to a later post or drop it.")

    elif platform == "medium":
        article = parse_article(text)
        minutes = max(1, math.ceil(article["word_count"] / profile["words_per_minute"]))
        result.update(article, reading_minutes=minutes, char_limit_exceeded=False)
        result["units"] = [{"index": 1, "words": article["word_count"], "over_limit": False}]
        low, high = profile["word_range"]
        if article["title"] is None:
            result["warnings"].append("No '# Title' line found.")
        elif len(article["title"]) > profile["max_title_chars"]:
            result["warnings"].append(f"Title is {len(article['title'])} chars (recommended: ≤{profile['max_title_chars']}).")
        if article["subtitle"] is None:
            result["warnings"].append("No subtitle line under the title.")
        if article["section_count"] < profile["min_sections"]:
            result["warnings"].append(f"{article['section_count']} '##' sections (recommended: ≥{profile['min_sections']}).")
        if not low <= article["word_count"] <= high:
            result["warnings"].append(f"{article['word_count']} words (guideline: {low}–{high}).")

    return result


def print_report(result: dict) -> None:
    platform = result["platform"]
    profile = PROFILES[platform]
    print(f"=== {profile['label']} Validation Report ===")

    if platform == "linkedin":
        print(f"Total Characters: {result['total_chars']} / {result['max_chars']} max")
        if result["char_limit_exceeded"]:
            print(f"  [FAIL] Post exceeds maximum character limit by {result['total_chars'] - result['max_chars']} chars.")
        else:
            print("  [PASS] Character count within platform limits.")
    elif platform == "x":
        print(f"Tier: {result['x_tier']} · Limit per post: {result['max_chars']} weighted characters")
        print(f"Posts: {len(result['units'])}")
        for unit in result["units"]:
            status = "FAIL" if unit["over_limit"] else "PASS"
            print(f"  [{status}] Post {unit['index']}: {unit['chars']} / {result['max_chars']}")
    else:
        print(f"Title: {result['title'] or '(missing)'}")
        print(f"Subtitle: {result['subtitle'] or '(missing)'}")
        print(f"Words: {result['word_count']} · Reading time: ~{result['reading_minutes']} min · Sections (##): {result['section_count']}")

    if result.get("visible_fold") is not None:
        print(f"\nFold Preview ({result['fold_reason']}):" if platform == "x" else f"\nMobile Fold Preview (~{profile['fold_chars']} chars / ~3 lines cutoff):")
        print("--------------------------------------------------")
        print(result["visible_fold"])
        print("--------------------------------------------------")
        if platform == "linkedin":
            print(f"(Cutoff triggered by: {result['fold_reason']})")

    print("\nQuality Checks:")
    if result["unfilled_hook"]:
        print("  [FAIL] Unreplaced [HOOK] / [TITLE] / [SUBTITLE] placeholder found in text.")
    else:
        print("  [PASS] Hook placeholder replaced.")

    limit = result["hashtag_limit"]
    if platform == "medium":
        if result["hashtag_count"]:
            print(f"  [WARN] {result['hashtag_count']} hashtags in the text; Medium uses tags (up to 5) instead.")
        else:
            print("  [PASS] No hashtags in text. Remember to choose up to 5 tags in the editor.")
    elif result["hashtag_count"] > limit:
        print(f"  [WARN] {result['hashtag_count']} hashtags found (recommended: 0–{limit}).")
    else:
        print(f"  [PASS] Hashtags: {result['hashtag_count']} (within safe range 0–{limit}).")

    for warning in result["warnings"]:
        print(f"  [WARN] {warning}")

    if result["slop_matches"]:
        print(f"  [WARN] Anti-slop / AI tell patterns detected ({len(result['slop_matches'])}):")
        for match in result["slop_matches"]:
            print(f"    - {match}")
    else:
        print("  [PASS] Zero anti-slop patterns detected.")

    if result["add_items"] or result["verify_items"]:
        print("\nPending User Input:")
        for item in result["add_items"]:
            print(f"  - Needs data: {item}")
        for item in result["verify_items"]:
            print(f"  - Needs verification: {item}")
    else:
        print("\nPending User Input: None (post is self-contained).")


def main():
    parser = argparse.ArgumentParser(description="Deterministic validator for LinkedIn, X and Medium posts")
    parser.add_argument("--platform", "-p", required=True, choices=sorted(PROFILES), help="Target platform profile")
    parser.add_argument("--x-tier", choices=["premium", "free"], default="premium", help="X account tier (default: premium)")
    parser.add_argument("--file", "-f", help="Path to file containing post text")
    parser.add_argument("--text", "-t", help="Raw post text string")
    parser.add_argument("--json", action="store_true", help="Output raw JSON")
    args = parser.parse_args()

    if args.text:
        content = args.text
    elif args.file:
        with open(args.file, "r", encoding="utf-8") as fp:
            content = fp.read()
    elif not sys.stdin.isatty():
        content = sys.stdin.read()
    else:
        sys.stderr.write("Error: Provide --file, --text, or piped input via stdin.\n")
        sys.exit(1)

    result = validate_post(content, args.platform, args.x_tier)
    fatal = result["char_limit_exceeded"] or result["unfilled_hook"]

    if args.json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print_report(result)
    sys.exit(1 if fatal else 0)


if __name__ == "__main__":
    main()
