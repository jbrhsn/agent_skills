"""What can be measured in a sound without hearing it: level, attacks, beat, silences."""
import math

import numpy as np

BARS = " ▁▂▃▄▅▆▇█"


def clock(t):
    return f"{t:.1f}s" if t < 60 else f"{int(t // 60)}:{t % 60:04.1f}"


def spark(values, lo=None, hi=None):
    v = np.asarray(values, float)
    lo, hi = v.min() if lo is None else lo, v.max() if hi is None else hi
    return "".join(BARS[int(round(x))] for x in np.clip((v - lo) / max(hi - lo, 1e-9), 0, 1) * 8)


def squeeze(values, n, how=np.mean):
    return [float(how(part)) for part in np.array_split(np.asarray(values, float), min(n, len(values)))]


def level(wav, rate=16000, step=0.1):
    n = int(rate * step)
    x = wav[:len(wav) // n * n].reshape(-1, n)
    return 20 * np.log10(np.sqrt((x ** 2).mean(axis=1)) + 1e-6)


def hits(wav, rate=16000, hop=160, low=False):
    """Attack strength every 10 ms, and the clearest attacks as [(time, strength)]. low: only the bass, where the beat is."""
    late = 0.02  # an attack shows as soon as the window reaches it, before the time the window starts at
    win = np.hanning(512)
    n = max(1, (len(wav) - 512) // hop)
    flux, last = np.zeros(n), None
    for i in range(n):
        mag = np.log1p(50 * np.abs(np.fft.rfft(wav[i * hop:i * hop + 512] * win)))[:6 if low else None]
        if last is not None:
            flux[i] = np.maximum(mag - last, 0).sum()
        last = mag
    flat = np.convolve(flux, np.ones(50) / 50, "same")
    lift = flux - flat
    line, out = lift.std() * 2.5, []
    for i in np.argsort(-lift):
        if lift[i] < line:
            break
        if all(abs(i - j) > 15 for j, _ in out):
            out.append((int(i), float(lift[i] / max(line, 1e-9))))
    return lift, sorted((i * hop / rate + late if i else 0.0, s) for i, s in out)


def pulse(lift):
    """(beats per minute, how steady 0-1). Low steadiness means there is no clear beat."""
    x = np.maximum(lift, 0) - np.maximum(lift, 0).mean()
    if len(x) < 800 or not x.any():
        return None, 0.0
    size = 2 ** math.ceil(math.log2(2 * len(x)))
    auto = np.fft.irfft(np.abs(np.fft.rfft(x, size)) ** 2)[:len(x)]
    auto /= auto[0]
    lags = np.arange(33, 101)               # 180 to 60 beats per minute
    best = lags[np.argmax([auto[k] + 0.5 * auto[2 * k] for k in lags])]
    return round(6000 / best), float(auto[best])


def quiet(db, least=0.4):
    low, out, start = db < max(-50, db.max() - 38), [], None
    for i, q in enumerate([*low, False]):
        if q and start is None:
            start = i
        elif not q and start is not None:
            if (i - start) * 0.1 >= least:
                out.append((round(start * 0.1, 1), round(i * 0.1, 1)))
            start = None
    return out


def grid(lift, bpm):
    """(first beat, seconds between beats): the even grid that catches the most attacks near this tempo."""
    best = (-1, 0, 60 / bpm)
    for step in 60 / bpm + np.arange(-0.012, 0.0121, 0.001):
        for start in np.arange(0, step, 0.02):
            at = np.round(np.arange(start, len(lift) / 100 - 0.03, step) * 100).astype(int)
            best = max(best, (float(np.maximum(np.maximum(lift[at], lift[np.minimum(at + 1, len(lift) - 1)]), 0).mean()), float(start), float(step)))
    return best[1] + 0.02, best[2]


def turns(db, near=1.0, least=5.0):
    """[(time, change in dB)] where the level steps up or down and stays there: drops, breaks, new sections. db has 10 values a second."""
    n = int(near * 10)
    power = np.concatenate([[0], np.cumsum(10 ** (np.asarray(db) / 10))])
    mean = lambda a, b: 10 * np.log10((power[b] - power[a]) / (b - a) + 1e-9)
    step = np.array([mean(i, i + n) - mean(i - n, i) if n <= i <= len(db) - n else 0 for i in range(len(db))])
    out = []
    for i in np.argsort(-np.abs(step)):
        if abs(step[i]) < least:
            break
        if all(abs(i - j) > 1.5 * n for j, _ in out):
            out.append((int(i), float(step[i])))
    return sorted((i / 10, s) for i, s in out)
