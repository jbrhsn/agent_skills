#!/usr/bin/env python3
"""Deterministic validator for LinkedIn posts.

Validates mobile-fold length, total character count, anti-slop patterns,
unresolved placeholders, and hashtag limits.

Usage:
    python3 scripts/validate_post.py --file path/to/post.txt
    python3 scripts/validate_post.py --text "Post body here..."
    cat post.txt | python3 scripts/validate_post.py

Exit codes:
    0: All checks passed (or only non-fatal warnings)
    1: Fatal check failed (exceeds character limit or missing input)
"""

import argparse
import re
import sys

MAX_CHARACTERS = 3000
MOBILE_FOLD_CHARS = 140
MAX_HASHTAGS = 3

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


def extract_hook_and_fold(text: str, fold_limit: int = MOBILE_FOLD_CHARS):
    """Estimate what is visible before the mobile fold (~140 chars or ~3 lines)."""
    lines = text.strip().split("\n")
    visible_lines = []
    char_count = 0
    cutoff_reason = "character limit"

    for i, line in enumerate(lines):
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


def validate_post(text: str) -> dict:
    total_chars = len(text)
    visible_fold, fold_reason = extract_hook_and_fold(text)

    # Placeholders
    add_items = re.findall(r"\[ADD:[^\]]+\]", text, flags=re.IGNORECASE)
    verify_items = re.findall(r"\[VERIFY:[^\]]+\]", text, flags=re.IGNORECASE)
    unfilled_hook = bool(re.search(r"\[HOOK\]", text, flags=re.IGNORECASE))

    # Hashtags
    hashtags = re.findall(r"(?:^|\s)(#[A-Za-z0-9_]+)", text)

    # Slop detection
    slop_matches = []
    for pattern, description in ANTI_SLOP_PATTERNS:
        matches = re.findall(pattern, text)
        if matches:
            slop_matches.append(description)

    return {
        "total_chars": total_chars,
        "char_limit_exceeded": total_chars > MAX_CHARACTERS,
        "visible_fold": visible_fold,
        "fold_reason": fold_reason,
        "add_items": add_items,
        "verify_items": verify_items,
        "unfilled_hook": unfilled_hook,
        "hashtags": hashtags,
        "hashtag_count": len(hashtags),
        "slop_matches": slop_matches,
    }


def main():
    parser = argparse.ArgumentParser(description="Deterministic validator for LinkedIn posts")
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

    result = validate_post(content)

    if args.json:
        import json
        print(json.dumps(result, indent=2))
        sys.exit(1 if result["char_limit_exceeded"] else 0)

    print("=== LinkedIn Post Validation Report ===")
    print(f"Total Characters: {result['total_chars']} / {MAX_CHARACTERS} max")
    if result["char_limit_exceeded"]:
        print(f"  [FAIL] Post exceeds maximum character limit by {result['total_chars'] - MAX_CHARACTERS} chars.")
    else:
        print("  [PASS] Character count within platform limits.")

    print(f"\nMobile Fold Preview (~{MOBILE_FOLD_CHARS} chars / ~3 lines cutoff):")
    print("--------------------------------------------------")
    print(result["visible_fold"])
    print("--------------------------------------------------")
    print(f"(Cutoff triggered by: {result['fold_reason']})")

    print("\nQuality Checks:")
    # Unfilled hook check
    if result["unfilled_hook"]:
        print("  [FAIL] Unreplaced [HOOK] placeholder found in text.")
    else:
        print("  [PASS] Hook placeholder replaced.")

    # Hashtags
    if result["hashtag_count"] > MAX_HASHTAGS:
        print(f"  [WARN] {result['hashtag_count']} hashtags found (recommended: 0–{MAX_HASHTAGS}).")
    else:
        print(f"  [PASS] Hashtags: {result['hashtag_count']} (within safe range 0–3).")

    # Anti-slop
    if result["slop_matches"]:
        print(f"  [WARN] Anti-slop / AI tell patterns detected ({len(result['slop_matches'])}):")
        for match in result["slop_matches"]:
            print(f"    - {match}")
    else:
        print("  [PASS] Zero anti-slop patterns detected.")

    # Pending inputs
    if result["add_items"] or result["verify_items"]:
        print("\nPending User Input:")
        for item in result["add_items"]:
            print(f"  - Needs data: {item}")
        for item in result["verify_items"]:
            print(f"  - Needs verification: {item}")
    else:
        print("\nPending User Input: None (post is self-contained).")

    sys.exit(1 if (result["char_limit_exceeded"] or result["unfilled_hook"]) else 0)


if __name__ == "__main__":
    main()

