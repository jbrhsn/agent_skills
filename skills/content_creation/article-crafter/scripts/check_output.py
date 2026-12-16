#!/usr/bin/env python3
"""Check the limits that are hard to count by eye in a LinkedIn post, X posts, or an idea scaffold.

Usage: python3 check_output.py FILE [FILE ...]
A file named draft.md is checked as an idea scaffold, x_posts*.md as X posts, anything else as a LinkedIn post.
Prints one line per problem, or OK. Exit status: 0 all OK, 1 problems found, 2 unreadable file.
"""
import re
import sys
from pathlib import Path

MAX_LINE_WORDS = 20  # references/linkedin.md Step 6: no line runs past about 20 words
MAX_PARAGRAPH_WORDS = 45  # roughly the 3 rendered lines a paragraph may take on a phone
MAX_POST_CHARS = 3000  # LinkedIn's hard limit
MAX_SCAFFOLD_WORDS = 150  # references/idea-mining.md: one screen above "## Your draft"
MAX_HOOK_WORDS = 12  # references/x.md Step 2: the first line of each post
MARKER = re.compile(r"^\s*(?:[-*•→↳>]|\d+[.)])\s+")


def check_post(text):
    problems = []
    for number, line in enumerate(text.splitlines(), 1):
        words = MARKER.sub("", line).split()
        if len(words) > MAX_LINE_WORDS:
            problems.append(f"line {number}: {len(words)} words (max {MAX_LINE_WORDS}), split it: {' '.join(words[:5])}...")
        if re.match(r"\s*#{1,6}\s", line) or "**" in line:
            problems.append(f"line {number}: Markdown syntax, use plain text")
    for block in re.split(r"\n\s*\n", text):
        lines = [line for line in block.splitlines() if line.strip()]
        words = len(block.split())
        if lines and not all(MARKER.match(line) for line in lines) and words > MAX_PARAGRAPH_WORDS:
            problems.append(f"paragraph of {words} words (max {MAX_PARAGRAPH_WORDS}), add a blank line inside it: {' '.join(block.split()[:5])}...")
    if len(text.strip()) > MAX_POST_CHARS:
        problems.append(f"post is {len(text.strip())} characters (max {MAX_POST_CHARS})")
    return problems


def check_x(text):
    problems = []
    for number, post in enumerate(re.findall(r"^```text\n(.*?)^```", text, re.M | re.S), 1):
        hook = post.strip().split("\n")[0].split()
        if len(hook) > MAX_HOOK_WORDS:
            problems.append(f"code block {number}: first line is {len(hook)} words (max {MAX_HOOK_WORDS}): {' '.join(hook[:5])}...")
    return problems


def check_scaffold(text):
    head, found, _ = text.partition("## Your draft")
    if not found:
        return ["no '## Your draft' heading"]
    words = len(head.split())
    if words > MAX_SCAFFOLD_WORDS:
        return [f"{words} words before '## Your draft' (max {MAX_SCAFFOLD_WORDS}): cut {words - MAX_SCAFFOLD_WORDS} or more"]
    return []


def main(paths):
    if not paths:
        print(__doc__.strip())
        return 2
    status = 0
    for name in paths:
        path = Path(name)
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError) as error:
            print(f"{name}: cannot read: {error}")
            status = 2
            continue
        check = check_scaffold if path.name == "draft.md" else check_x if path.name.startswith("x_posts") else check_post
        problems = check(text)
        for problem in problems or ["OK"]:
            print(f"{name}: {problem}")
        if problems and not status:
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
