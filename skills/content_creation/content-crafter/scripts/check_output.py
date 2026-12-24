#!/usr/bin/env python3
"""Check the limits that are hard to count by eye in a LinkedIn post, X posts, or an idea scaffold.

Usage: uv run check_output.py FILE [FILE ...]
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
LONG_X_POST_CHARS = 1200  # references/x.md: from here it is a long post, written only on request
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
    problems, number = [], 0
    for block in re.finditer(r"^```text\n(.*?)^```", text, re.M | re.S):
        before = text[:block.start()].rstrip().rsplit("\n", 1)[-1]
        if "self-reply" in before.lower():  # a self-reply extends the post, so it needs no hook
            continue
        number += 1
        post = block.group(1).strip()
        hook = post.split("\n")[0].split()
        if len(hook) > MAX_HOOK_WORDS:
            problems.append(f"post {number}: first line is {len(hook)} words (max {MAX_HOOK_WORDS}): {' '.join(hook[:5])}...")
        if len(post) >= LONG_X_POST_CHARS:
            problems.append(f"post {number}: {len(post)} characters (keep under {LONG_X_POST_CHARS} unless the user asked for a long post or article)")
    return problems


def check_scaffold(text):
    head, found, _ = text.partition("## Your draft")
    if not found:
        return ["no '## Your draft' heading"]
    words = len(head.split())
    if words > MAX_SCAFFOLD_WORDS:
        return [f"{words} words before '## Your draft' (max {MAX_SCAFFOLD_WORDS}): cut {words - MAX_SCAFFOLD_WORDS} or more"]
    return []


def run_check(path, text):
    if path.name == "draft.md":
        return check_scaffold(text)
    if path.name.startswith("x_posts"):
        return check_x(text)
    return check_post(text)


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
        problems = run_check(path, text)
        for problem in problems or ["OK"]:
            print(f"{name}: {problem}")
        if problems and not status:
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
