"""Where speech can be cut: silences, sounds without words, repeated lines, and turning kept words into exact times."""
import numpy as np

from align import key, pieces

STEP = 0.01                    # the level is measured every 10 ms
LEAD, TAIL = 0.07, 0.12        # breath left before the first and after the last word of a part


def envelope(wav, rate):
    """Level in dB. High tones count more, so that room rumble does not hide a soft s or f at the end of a word."""
    n = int(rate * STEP)
    wav = np.append(wav[:1], wav[1:] - 0.95 * wav[:-1])
    x = np.pad(wav, (n, n))
    power = np.concatenate([[0], np.cumsum(x.astype(np.float64) ** 2)])
    at = np.arange(0, len(wav) // n) * n
    return 10 * np.log10((power[at + 3 * n] - power[at]) / (3 * n) + 1e-10)


def voicing(wav, rate):
    """'1' for every 10 ms in which a voice sounds, so with a steady pitch, else '0'. Breath, clicks and noise have none, nor does a whisper."""
    from scipy import signal
    x = signal.sosfiltfilt(signal.butter(4, [70, 1000], "band", fs=rate, output="sos"), wav)[::rate // 8000]
    r, n, step = 8000, 320, 80
    shape = np.hanning(n)
    echo = lambda s: np.fft.irfft(np.abs(np.fft.rfft(s, 2 * n)) ** 2)[..., :n]
    own = echo(shape)
    x, out = np.pad(x, (n // 2, n)), []
    for i in range(0, max(0, len(x) - n - n // 2), step * 1000):         # some seconds at a time, to spare the memory
        s = np.lib.stride_tricks.sliding_window_view(x[i:i + step * 999 + n], n)[::step]
        e = echo((s - s.mean(1, keepdims=True)) * shape)
        out.append((e / np.maximum(e[:, :1], 1e-9) / (own / own[0] + 1e-3))[:, r // 400:r // 70].max(1) > 0.75)
    return "".join("1" if v else "0" for v in np.concatenate(out)) if out else ""


def has_voice(v, a, b):
    """Is somebody saying something between these times, even if no word was understood? None if it was not measured."""
    if "voiced" not in v:
        return None
    db, i, j = np.array(v["db"]), int(a / STEP), int(b / STEP) + 1
    floor, talk = np.percentile(db, 8), np.percentile(db, 85)
    return v["voiced"][i:j].count("1") * STEP >= 0.06 and float(db[i:j].max(initial=floor)) > floor + 0.5 * (talk - floor)


def still_sounding(word, end, gaps):
    """The time until which the last word goes on, if a part that ends here cuts it off; else None."""
    if any(a - 0.03 <= end <= b + 0.03 for a, b in gaps):
        after = next(((a, b) for a, b in gaps if a - 0.03 <= end <= b + 0.03))[1]
        if word["end"] - after < 0.06:
            return None                              # it ends in a pause that is not inside the word
        return next((a for a, _ in gaps if a >= word["end"] - 0.05), None)
    since = max((b for a, b in gaps if b <= end), default=0.0)
    return next((a for a, _ in gaps if a > end), None) if since < word["end"] else None


def silences(db, least=0.12):
    """[(start, end)] in seconds. The line lies between this recording's own room noise and its own speech."""
    floor, talk = np.percentile(db, 8), np.percentile(db, 85)
    low, out, start = db < floor + 0.25 * (talk - floor), [], None
    edges = np.flatnonzero(np.diff(np.r_[True, low, True].astype(int)))
    for a, b in zip(edges[::2], edges[1::2]):      # a click of a few hundredths of a second is not speech
        if b - a <= 6:
            low[a:b] = True
    for i, q in enumerate([*low, False]):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * STEP >= least:
                out.append((round(start * STEP, 3), round(i * STEP, 3)))
            start = None
    return out


def tidy(words, gaps):
    """Whisper lets words begin or end inside a pause; move those edges to where the sound is."""
    for a, b in zip(words, words[1:]):              # an end far inside the next words is wrong and would drag the word away
        a["end"] = max(a["start"] + 0.02, min(a["end"], b["start"]))
    for w in words:                                 # nobody says one word for so long: it ends at its first real pause
        if w["end"] - w["start"] > 2.5:
            w["end"] = next((a for a, b in gaps if a > w["start"] + 0.25 and b - a >= 0.25), w["end"])
        for a, b in gaps:
            if b - a < 0.15 or b <= w["start"] or a >= w["end"]:
                continue
            if a <= w["start"] and b >= w["end"]:      # wholly in silence: it belongs to the sound on the nearer side
                near = w["start"] - a <= b - w["end"]
                w["start"], w["end"] = (a - 0.08, a) if near else (b, b + 0.08)
                break
            if a <= w["start"] and b < w["end"]:
                w["start"] = b
            elif a > w["start"] and b >= w["end"]:
                w["end"] = a
            elif a > w["start"] and b < w["end"]:      # a pause inside the word: keep the longer side
                if a - w["start"] >= w["end"] - b:
                    w["end"] = a
                else:
                    w["start"] = b
    for a, b in zip(words, words[1:]):
        b["start"] = max(b["start"], a["start"] + 0.02)
        a["end"] = max(a["start"] + 0.02, min(a["end"], b["start"]))
    return words


def unheard(words, gaps, total):
    """Sounds between two pauses in which no word was heard: perhaps "um", a cough or a click."""
    edges, out = [0.0, *[t for g in gaps for t in g], total], []
    for a, b in zip(edges[::2], edges[1::2]):
        if b - a >= 0.12 and not any(min(b, w["end"]) - max(a, w["start"]) > 0.04 for w in words):
            out.append((a, b))
    return out


def after_pauses(ear, wav, rate, gaps):
    """What is heard first after each pause. Whisper sometimes puts a word before a pause that is spoken after it."""
    out = []
    for g, b in gaps:
        if b - g >= 0.3 and b < len(wav) / rate - 0.3:
            still = np.zeros(rate // 2, np.float32)
            part = np.concatenate([still, wav[int((b - 0.05) * rate):int((b + 1.7) * rate)], still])
            out.append([g, b, [key(p) for w, _, _ in ear.words(part) for p in pieces(w)][:4]])
    return out


def put_right(ws, after, gaps):
    """Moves such a word behind the pause. Returns the words that were moved."""
    moved = []
    for g, b, heard in after:
        i = next((i for i, w in enumerate(ws) if w["start"] > g + 0.05), None)
        if not i or key(ws[i - 1]["text"]) == key(ws[i]["text"]):
            continue
        x, y = key(ws[i - 1]["text"]), key(ws[i]["text"])
        stop = next((s for s, _ in gaps if s > b), None)
        if stop and x in heard[:2] and ws[i]["start"] >= stop and stop - b >= 0.2 and ws[i - 1]["end"] <= g + 0.05:
            ws[i - 1].update(start=round(b, 3), end=round(stop, 3))          # a sound between two pauses that had no word, and it is this one
            moved.append(ws[i - 1]["text"])
            continue
        if any(p == x and q == y for p, q in zip(heard[:2], heard[1:3])):
            late = max(ws[i]["start"], b + 0.12)
            if i > 1:
                stop = next((s for s, t in gaps if s > ws[i - 2]["start"] + 0.25 and t - s >= 0.25), g)
                ws[i - 2]["end"] = max(ws[i - 2]["end"], round(min(g, stop, ws[i - 1]["end"]), 3))       # that sound belongs to the word before, up to its pause
            ws[i - 1].update(start=round(b, 3), end=round(late, 3))
            ws[i].update(start=round(late, 3), end=round(max(ws[i]["end"], late + 0.1), 3))
            moved.append(ws[i - 1]["text"])
    return moved


def repeats(words, least=3, near=40):
    """[(first, last, again)]: word numbers of a line that starts again later. The first try is usually the one to remove."""
    keys, out, i = [key(w["text"]) for w in words], [], 0
    while i < len(keys) - least:
        for j in range(i + 1, min(i + near, len(keys) - least + 1)):
            n = 0
            while j + n < len(keys) and i + n < j and keys[i + n] == keys[j + n]:
                n += 1
            if (n >= least and j - i <= 8 * n) or (n == j - i and n >= 1 and len(keys[i]) > 1):
                out.append((i + 1, j, j + 1))
                i = j - 1
                break
        i += 1
    return out


def snap(t, gaps, db, start):
    """The nearest pause, or else the quietest moment close by. Returns (time, found a pause)."""
    if start:       # speech begins where a pause ends
        near = [(abs(b - t), max(a, b - LEAD)) for a, b in gaps if abs(b - t) < 0.4]
    else:
        near = [(abs(a - t), min(b, a + TAIL)) for a, b in gaps if abs(a - t) < 0.4]
    if near:
        return min(near)[1], True
    lo, hi = max(0, int((t - 0.12) / STEP)), int((t + 0.12) / STEP) + 1
    return (lo + int(np.argmin(db[lo:hi]))) * STEP if lo < len(db) else t, False


def stretches(words, ranges, gaps, db, pause, total, before=None, after=None):
    """Kept words -> [(in, out)] with long pauses shortened. Also returns the word numbers where no pause was found.
    before, after: the kept word on the other side of a row's edge; if it is the neighbour and no pause lies between, the sound simply runs on."""
    out, hard = [], []
    for a, b in ranges:
        t0, ok0 = snap(words[a - 1]["start"], gaps, db, True)
        t1, ok1 = snap(words[b - 1]["end"], gaps, db, False)
        # never reach into a neighbour that is not kept: a pause beyond that word is not a pause at this one
        if a > 1 and ok0 and t0 < words[a - 2]["end"] - 0.12:
            t0, ok0 = snap(words[a - 1]["start"], [], db, True)
        if b < len(words) and ok1 and t1 > words[b]["start"] + 0.12 + TAIL:
            t1, ok1 = snap(words[b - 1]["end"], [], db, False)
        if a > 1 and before == a - 1 and not ok0:
            t0, ok0 = words[a - 1]["start"], True
        if after == b + 1 and not ok1:
            t1, ok1 = words[b]["start"], True
        if not ok0 and a > 1:
            hard.append(a)
        if not ok1 and b < len(words):
            hard.append(b)
        now = max(0.0, t0)
        for g0, g1 in gaps:
            if g0 > now and g1 < t1 and g1 - g0 > pause + 0.08:
                out.append((now, g0 + pause * 0.55))
                now = g1 - pause * 0.45
        out.append((now, min(t1, total)))
    return out, hard
