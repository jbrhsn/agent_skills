"""Listen-first list for clip review. Started by the `check` of generate.py and clone.py.

Transcribes each clip locally, compares it with the text beside it (04.wav, 04.txt) and measures loudness.
print_words() prints word timings of a recording instead, to find a clean cut for a voice reference.
"""
import difflib
import re
from pathlib import Path

import numpy as np

from repo_env import INDIC, die
from whisper_words import Listener, load_audio

UNITS = {w: n for n, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen "
    "seventeen eighteen nineteen".split())}
TENS = {w: n * 10 for n, w in enumerate("twenty thirty forty fifty sixty seventy eighty ninety".split(), 2)}
CJK = r"[\u3040-\u30ff\u3400-\u9fff]"
LOUD_DB = 2.5


def numbers(words):
    """English number words to digits, so "forty-eight" equals "48" and "twenty twenty-six" equals "2026"."""
    out, i = [], 0
    while i < len(words):
        w = words[i]
        if w == "a" and words[i + 1:i + 2] in (["hundred"], ["thousand"]):
            i += 1
            continue
        if w not in UNITS and w not in TENS and w not in ("hundred", "thousand"):
            out.append(w)
            i += 1
            continue
        total = cur = 0
        start = i
        while i < len(words):
            w = words[i]
            if w == "and" and i > start and words[i - 1] in ("hundred", "thousand") and \
                    words[i + 1:i + 2] and (words[i + 1] in UNITS or words[i + 1] in TENS):
                pass
            elif w == "hundred":
                cur = max(cur, 1) * 100
            elif w == "thousand":
                total, cur = total + max(cur, 1) * 1000, 0
            elif w in TENS:
                cur = cur * 100 + TENS[w] if cur % 100 else cur + TENS[w]
            elif w in UNITS and (i == start or cur % 100 == 0 or (cur % 10 == 0 and cur % 100 >= 20 and UNITS[w] < 10)):
                cur += UNITS[w]
            else:
                break
            i += 1
        out.append(str(total + cur))
    return out


def tokens(text, language):
    text = re.sub(r"\bvs\b", "versus", text.lower()).replace("’", "'").replace("%", " percent ")
    text = re.sub(r"(?<=\d),(?=\d{3})", "", text)
    if language == "English":
        for short, full in (("n't", " not"), ("'re", " are"), ("'ve", " have"), ("'ll", " will")):
            text = text.replace(short, full)
    words = re.findall(CJK + rf"|(?:[^\W_]|[{INDIC}])+", re.sub(f"({CJK})", r" \1 ", text.replace("'", "")))
    return numbers(words) if language == "English" else words


def differences(want, got, language):
    a, b = tokens(want, language), tokens(got, language)
    out = []
    for op, i, j, k, m in difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes():
        if op != "equal" and "".join(a[i:j]) != "".join(b[k:m]):  # "chat gpt" is "chatgpt"
            out.append((" ".join(a[max(0, i - 1):j + 1]), " ".join(b[max(0, k - 1):m + 1])))
    return out


def print_words(root, path, language):
    wav = load_audio(root, path)
    print(" ".join(f"{w}[{s:.2f}-{e:.2f}]" for w, s, e in Listener(root, language).words(wav)))


def longest_gap(wav, rate=16000):
    """Seconds of the longest quiet stretch inside a clip."""
    n = rate // 50
    loud = np.flatnonzero(np.sqrt((wav[:len(wav) // n * n].reshape(-1, n) ** 2).mean(axis=1)) > 0.004)
    return float(np.diff(loud).max() / 50) if len(loud) > 1 else 0.0


def check(root, review, language, words=True):
    """words=False: Whisper base cannot follow this language, so only speed, level and gaps are measured."""
    clips = [p for p in sorted(Path(review).glob("*.wav")) if p.with_suffix(".txt").is_file()]
    if not clips:
        die(f"no clips with text in {review}; make the clips first")
    listener, flagged, level, speed = Listener(root, language) if words else None, {}, {}, {}
    for p in clips:
        wav = load_audio(root, p)
        level[p.stem] = 10 * np.log10(float((wav ** 2).mean()) + 1e-12)
        text = p.with_suffix(".txt").read_text(encoding="utf-8")
        if not words:
            speed[p.stem] = len(re.findall(rf"[^\W_]|[{INDIC}]", text)) / (len(wav) / 16000)
            gap = longest_gap(wav)
            if gap > 1.2:
                flagged.setdefault(p.stem, []).append(f"{gap:.1f} s of silence inside")
            continue
        for x, y in differences(text, listener.text(wav), language):
            flagged.setdefault(p.stem, []).append(f'script "{x}", heard "{y}"')
    mid = float(np.median(list(level.values())))
    for name, db in level.items():
        if len(clips) > 2 and abs(db - mid) > LOUD_DB:
            flagged.setdefault(name, []).append(f"{abs(db - mid):.1f} dB {'louder' if db > mid else 'quieter'} than the typical clip")
    usual = float(np.median(list(speed.values()))) if len(speed) > 2 else 0
    for name, v in speed.items():
        if usual and not 0.65 < v / usual < 1.5:
            flagged.setdefault(name, []).append("spoken much " + ("faster" if v > usual else "slower") + " than the other lines; words may be missing or repeated")
    print(f"{len(clips)} clips checked, {len(clips) - len(flagged)} with nothing to report")
    for name in sorted(flagged):
        print(f"LISTEN {name}: " + "; ".join(flagged[name]))
    if not words:
        print(f"Only speed, level and gaps were measured: nothing here understands {language}, so somebody who does must listen to every clip.")
        return
    print("The checker is a small model that often mishears clear speech, so this is a list to listen to first, "
          "not a list of errors. It cannot judge tone, likeness or pacing.")
