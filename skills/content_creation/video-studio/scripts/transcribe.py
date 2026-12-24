"""Speech to text: the words of a recording or video as .txt and .srt, heard on this computer.

  transcribe.py FILE [--language English] [--out FOLDER]      FILE.txt with a time before each paragraph, FILE.srt, and the word times in FILE_words.json
  transcribe.py FILE --text corrected.txt                     after the user corrected the text: the subtitles again, with their words and the old times
"""
import argparse
import json
import re
import sys
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True  # keep the skill folder clean

from align import align
from repo_env import die, repo_root
from sound import subtitles
from whisper_words import CODES, RATE, UNHEARD, listen_long, load_audio

TIME = r"^\[(?:\d+:)?\d+:\d\d\]\s*"


def clock(t):
    h, m, s = int(t) // 3600, int(t) // 60 % 60, int(t) % 60
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def paragraphs(words):
    """A new one after a long pause, or at the end of a sentence once it is long enough to read."""
    out, now = [], []
    for w, after in zip(words, [*words[1:], None]):
        now.append(w)
        ends = re.search(r"[.!?]['\"”]?$", w["text"])
        if not after or after["start"] - w["end"] > 2 or ends and (after["start"] - w["end"] > 1 or len(now) > 60):
            out.append(now)
            now = []
    return out


def write_srt(file, words, total):
    file.write_text(subtitles(SimpleNamespace(spoken=words, total=total, fps=1)), encoding="utf-8")


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--language", default="English", help=f"what is spoken: {', '.join(CODES)}, or Auto")
    ap.add_argument("--out", help="folder for the results; default: beside the file")
    ap.add_argument("--text", help="the text as the user corrected it")
    ap.add_argument("--again", action="store_true", help="overwrite an earlier transcript")
    a = ap.parse_args()
    src = Path(a.file)
    if not src.is_file():
        die(f"{src} is not there")
    language = a.language.capitalize()
    if language in UNHEARD:
        die(f"the local listener cannot follow {language}. Tell the user; there is no transcript in this language")
    if language not in {*CODES, "Auto"}:
        die(f"unknown language {a.language}; use {', '.join(CODES)}, or Auto")
    out = Path(a.out) if a.out else src.parent
    out.mkdir(parents=True, exist_ok=True)
    txt, srt, times = (out / f"{src.stem}{e}" for e in (".txt", ".srt", "_words.json"))

    if a.text:
        if not times.is_file():
            die(f"{times} is missing; transcribe the file first, without --text")
        known, text = json.loads(times.read_text(encoding="utf-8")), Path(a.text)
        if not text.is_file():
            die(f"{text} is not there")
        lines = [re.sub(TIME, "", l).strip() for l in text.read_text(encoding="utf-8").splitlines()]
        words, same = align([l for l in lines if re.search(r"\w", l)], [(w["text"], w["start"], w["end"]) for w in known["words"]], known["seconds"])
        write_srt(srt, words, known["seconds"])
        print(f"{srt}: subtitles with the corrected words; {same:.0%} of them are as they were heard")
        if same < 0.7:
            print("CHECK the text differs a lot from what was heard. Is it the right file? The times may be off")
        return

    there = [str(f) for f in (txt, srt) if f.exists()]
    if there and not a.again:
        die(f"{' and '.join(there)} would be overwritten. After corrections in the text use --text; for a new transcript --again, or --out for another folder")
    wav = load_audio(repo_root(), src)
    if len(wav) < RATE / 2:
        die(f"{src} has no sound")
    total = len(wav) / RATE
    if total > 240:
        print(f"Listening to {clock(total)}, about {max(1, round((30 + total / 8) / 60))} min", flush=True)
    heard, doubt = listen_long(repo_root(), wav, None if language == "Auto" else language)
    words = [{"text": w, "start": round(s, 2), "end": round(e, 2)} for w, s, e in heard]
    if not words:
        die("no speech was heard")
    times.write_text(json.dumps({"file": src.name, "language": language, "seconds": round(total, 2), "words": words}, ensure_ascii=False), encoding="utf-8")
    txt.write_text("\n\n".join(f"[{clock(p[0]['start'])}] " + " ".join(w["text"] for w in p) for p in paragraphs(words)) + "\n", encoding="utf-8")
    write_srt(srt, words, total)
    print(f"{txt}: {len(words)} words from {clock(total)}\n{srt}: subtitles\n{times}: when each word is spoken")
    if doubt:
        print(f"CHECK not clearly understood at {', '.join(dict.fromkeys(clock(s) for s, _ in doubt))}; read these places, and ask the user where the sense does not settle it")


if __name__ == "__main__":
    main()
