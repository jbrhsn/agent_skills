"""Give every word of the script a start and an end, from what Whisper heard and, if there is one, the voice manifest."""
import difflib
import re

from repo_env import INDIC, die

SPOKEN = re.compile(r"[^\W_]")


def key(word):
    return re.sub(rf"[^\w{INDIC}]|_", "", word.lower().replace("&", "and"))


def pieces(text):
    """Spoken words of a text, as written. Dashes and other marks that stand alone are not words."""
    text = re.sub(r"(?<=\w)[—–](?=\w)|(?<=\w)-(?=\w)", " ", text)  # Whisper splits "forty-eight" or writes 48
    return [w for w in text.split() if SPOKEN.search(w)]


def script_lines(text):
    """Paragraphs to speak: no blank lines, <tags>, headings or comments."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    return [s for s in (re.sub(r"<[^>]+>", "", line).strip() for line in text.splitlines())
            if s and not s.startswith("#") and SPOKEN.search(s)]


def align(lines, heard, total):
    """Returns ([{text, start, end, line, sure}], share of words matched). `heard` is [(word, start, end)]."""
    words = [{"text": w, "line": n} for n, line in enumerate(lines, 1) for w in pieces(line)]
    got = [(key(p), s + (e - s) * i / len(ps), s + (e - s) * (i + 1) / len(ps))
           for w, s, e in heard for ps in [pieces(w)] for i, p in enumerate(ps)]
    if not words or not got:
        die("no words to align")
    a, b = [key(w["text"]) for w in words], [g[0] for g in got]
    matched, prev_end = 0, 0.0
    ops = difflib.SequenceMatcher(None, a, b, autojunk=False).get_opcodes()
    for op, i, j, k, m in ops:
        if op == "insert":
            continue
        if op == "equal":
            for q in range(j - i):
                words[i + q].update(start=got[k + q][1], end=got[k + q][2], sure=True)
            matched += j - i
        else:  # heard differently ("17%" for "seventeen percent"): share the time by word length
            t0 = got[k][1] if m > k else prev_end
            t1 = got[m - 1][2] if m > k else (got[k][1] if k < len(got) else total)
            size = sum(len(x) + 1 for x in a[i:j])
            for q in range(i, j):
                step = (max(t1, t0) - t0) * (len(a[q]) + 1) / size
                words[q].update(start=t0, end=t0 + step, sure=m > k)
                t0 += step
        prev_end = words[j - 1]["end"]
    return words, matched / len(words)


def match_breaks(breaks, gaps):
    """Which heard pause belongs to which full stop or comma: near where the length of the text puts it, and long. A comma may go without one.
    breaks: [(word index, expected time, how sorely a pause is missed)], gaps: [(seconds, start, end)]. Returns [(word index, gap)]."""
    best = {(0, 0): (0.0, [])}
    for b in range(len(breaks) + 1):
        for g in range(len(gaps) + 1):
            if (b, g) not in best:
                continue
            cost, got = best[b, g]
            steps = []
            if b < len(breaks):
                steps.append(((b + 1, g), cost + breaks[b][2], got))
            if g < len(gaps):
                steps.append(((b, g + 1), cost, got))
            if b < len(breaks) and g < len(gaps):
                far = abs((gaps[g][1] + gaps[g][2]) / 2 - breaks[b][1])
                steps.append(((b + 1, g + 1), cost + far * 0.6 - min(gaps[g][0], 0.6), [*got, (breaks[b][0], gaps[g])]))
            for place, c, way in steps:
                if place not in best or c < best[place][0]:
                    best[place] = (c, way)
    return best[len(breaks), len(gaps)][1]


def spread(lines, clips, wav, rate):
    """Word times without Whisper, for a language it cannot follow: the manifest gives each line, the pauses heard inside it give the
    sentence and comma breaks, and the words between two breaks share the time by their length."""
    import numpy as np
    by_line, out, n = {}, [], rate // 100
    for c in clips:
        by_line.setdefault(c["line"], []).append(c)
    for number, line in enumerate(lines, 1):
        mine = by_line[number]
        lo, hi = mine[0]["start"], mine[-1]["start"] + mine[-1]["seconds"]
        words = pieces(line)
        size = [len(key(w)) + 1 for w in words]
        part = wav[int(lo * rate):int(hi * rate)]
        level = np.sqrt((part[:len(part) // n * n].reshape(-1, n) ** 2).mean(axis=1))
        loud = np.flatnonzero(level > 0.02 * level.max()) if len(level) else []
        gaps = [((b - a) / 100, lo + a / 100, lo + b / 100) for a, b in zip(loud, loud[1:]) if b - a > 9]
        breaks = [(i + 1, lo + (hi - lo) * sum(size[:i + 1]) / sum(size), 1.0 if re.search(r"[.?!।…]$", w) else 0.4)
                  for i, w in enumerate(words[:-1]) if re.search(r"[.?!,;:।…]$", w)]
        cuts = match_breaks(breaks, gaps)
        edges = list(zip([0, *(b for b, _ in cuts)], [*(b for b, _ in cuts), len(words)]))
        times = list(zip([lo, *(g[2] for _, g in cuts)], [*(g[1] for _, g in cuts), hi]))
        for (i, j), (t0, t1) in zip(edges, times):
            step = (t1 - t0) / sum(size[i:j])
            for q in range(i, j):
                out.append({"text": words[q], "line": number, "start": t0, "end": t0 + size[q] * step, "sure": False})
                t0 = out[-1]["end"]
    return out


def snap_to_manifest(words, clips):
    """The voice flow knows exactly when each line starts and stops; Whisper is only right to about 0.1 s."""
    for c in clips:
        mine = [w for w in words if w["line"] == c["line"]]
        if not mine:
            continue
        lo, hi = c["start"], c["start"] + c["seconds"]
        mine[0]["start"] = lo
        for w in mine:
            w["start"], w["end"] = min(max(w["start"], lo), hi), min(max(w["end"], lo), hi)
        mine[-1]["end"] = max(hi - 0.05, mine[-1]["start"])
