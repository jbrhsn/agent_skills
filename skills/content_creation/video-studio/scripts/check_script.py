#!/usr/bin/env python3
"""Check a video's text files for what is hard to see by eye. Standard library only, so it needs no setup.

Usage: uv run check_script.py FILE [FILE ...]
youtube_script*.md: finds what a voice would read aloud by mistake, and prints the runtime and the start time of each paragraph.
youtube_visuals*.md: matched against the script beside it with the same version suffix.
youtube_seo*.md: description length and the rules for chapters.
Prints one line per problem, or OK. Exit status: 0 all OK, 1 problems found, 2 unreadable or unknown file.
"""
import re
import sys
from pathlib import Path

WORDS_PER_MINUTE = 150  # flows/script.md: a common speaking pace; pauses and demos come on top
MAX_DESCRIPTION_CHARS = 5000  # YouTube's hard limit
MIN_CHAPTER_SECONDS = 10  # YouTube ignores chapters shorter than this
NOT_SPOKEN = {
    "a heading": r"^\s*#{1,6}\s",
    "bold or code marks": r"\*\*|`",
    "brackets": r"[\[\]<>{}]",
    "a link": r"https?://|www\.",
    "a timestamp": r"^\s*\(?\d{1,2}:\d{2}\b",
    "a list marker or rule": r"^\s*(?:[-*•]\s|\d+[.)]\s|---)",
    "a speaker or cue label": r"^\s*(?:voice(?:over)?|vo|narrator|host|visual|scene|hook|intro|outro|pause)\s*:",
}


def clock(seconds):
    return f"{int(seconds) // 60}:{int(seconds) % 60:02d}"


def check_script(text):
    problems = []
    for number, line in enumerate(text.splitlines(), 1):
        for label, pattern in NOT_SPOKEN.items():
            if re.search(pattern, line, re.I):
                problems.append(f"line {number}: {label} would be read aloud, move it to the visuals file: {line.strip()[:40]}")
    return problems


def print_timeline(name, text):
    paragraphs = [block.split() for block in re.split(r"\n\s*\n", text) if block.strip()]
    total = sum(map(len, paragraphs))
    print(f"{name}: {total} words, about {clock(total * 60 / WORDS_PER_MINUTE)} at {WORDS_PER_MINUTE} words a minute, before pauses and demos")
    spoken = 0
    for words in paragraphs:
        print(f"  {clock(spoken * 60 / WORDS_PER_MINUTE)}  {' '.join(words[:6])}...")
        spoken += len(words)


def normalise(text):
    return " ".join(text.replace("’", "'").replace("“", '"').replace("”", '"').split())


def check_visuals(text, script_path):
    if not script_path.exists():
        return [f"no {script_path.name} beside it, so the Voice lines were not matched"]
    script = normalise(script_path.read_text(encoding="utf-8"))
    problems, end, beats = [], 0, 0
    for cue in re.findall(r"^\s*[-*]?\s*\*\*Voice:\*\*\s*(.+)$", text, re.M):
        beats += 1
        cue = normalise(cue)
        if cue.lower().startswith("(silent"):
            continue
        if cue in script[end:]:  # the whole line quoted, including any "..." the script itself holds
            parts = [cue]
        else:
            parts = [part.strip() for part in re.split(r"\.\.\.|…", cue.strip('"')) if part.strip()]
        for index, part in enumerate(parts):
            found = script.find(part, end)
            if found < 0:
                problems.append(f"Voice words not in the script at this point, copy them exactly: {part[:50]}")
                break
            skipped = script[end:found].split()
            if index == 0 and len(skipped) > 0:
                problems.append(f"no visual for {len(skipped)} spoken words before this beat: {' '.join(skipped[:6])}...")
            end = found + len(part)
    if not beats:
        return ["no **Voice:** lines found"]
    left = re.findall(r"\w+", script[end:])
    if left and not problems:
        problems.append(f"no visual for the last {len(left)} spoken words: {' '.join(left[:6])}...")
    return problems


def check_seo(text):
    problems = []
    section = re.search(r"^## Description\s*\n+```\w*\n(.*?)^```", text, re.M | re.S)
    if not section:
        return ["no code block under '## Description'"]
    description = section.group(1)
    if len(description) > MAX_DESCRIPTION_CHARS:
        problems.append(f"description is {len(description)} characters (max {MAX_DESCRIPTION_CHARS})")
    stamps = re.findall(r"^(?:(\d+):)?(\d{1,2}):(\d{2})\s", description, re.M)
    times = [int(hours or 0) * 3600 + int(minutes) * 60 + int(seconds) for hours, minutes, seconds in stamps]
    if times:
        if times[0] != 0:
            problems.append("the first chapter must start at 0:00")
        if len(times) < 3:
            problems.append(f"{len(times)} chapters (YouTube needs at least 3), add some or remove them all")
        for before, after in zip(times, times[1:]):
            if after - before < MIN_CHAPTER_SECONDS:
                problems.append(f"chapter at {clock(after)} starts less than {MIN_CHAPTER_SECONDS} seconds after {clock(before)}")
    return problems


def run_check(path, text):
    if path.name.startswith("youtube_script"):
        return check_script(text)
    if path.name.startswith("youtube_visuals"):
        return check_visuals(text, path.with_name(path.name.replace("youtube_visuals", "youtube_script", 1)))
    if path.name.startswith("youtube_seo"):
        return check_seo(text)
    return None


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
        if problems is None:
            print(f"{name}: unknown file; the name must begin with youtube_script, youtube_visuals or youtube_seo")
            status = 2
            continue
        if path.name.startswith("youtube_script"):
            print_timeline(name, text)
        for problem in problems or ["OK"]:
            print(f"{name}: {problem}")
        if problems and not status:
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
