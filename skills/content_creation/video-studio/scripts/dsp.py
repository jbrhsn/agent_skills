"""DSP building blocks for sound effects. NumPy/SciPy only, CPU only.

Conventions
  - Mono signals are float arrays of shape (n,), stereo is (n, 2). Sample rate is SR.
  - Anything called `f` may be a number or an array of length n (a curve over time).
  - Pass the `rng` you were given to anything random, so a seed reproduces a sound.
"""
import numpy as np
from scipy import signal

SR = 44100


# ---------- time and curves ----------
def ns(sec):
    """Seconds to a sample count."""
    return max(1, int(round(sec * SR)))


def tt(sec):
    """Time axis in seconds."""
    return np.arange(ns(sec)) / SR


def curve(sec, points, log=False):
    """Breakpoint curve. points = [(time_fraction 0..1, value), ...].
    log=True interpolates geometrically: use it for frequencies."""
    xs, ys = zip(*points)
    ys = np.asarray(ys, float)
    u = np.linspace(0, 1, ns(sec))
    return np.exp(np.interp(u, xs, np.log(ys))) if log else np.interp(u, xs, ys)


def decay(sec, t60, attack=0.001):
    """Percussive envelope: short attack, then exponential fall of 60 dB in t60 s."""
    t = tt(sec)
    return np.minimum(1, t / max(attack, 1e-5)) * np.exp(-6.908 * t / t60)


def drift(sec, rng, rate=1.0, lo=0.0, hi=1.0):
    """Smooth random movement, about `rate` changes per second (gusts, flutter)."""
    n = ns(sec)
    k = max(4, int(np.ceil(sec * rate)) + 3)
    pts = rng.random(k)
    x = np.linspace(0, k - 1, n)
    i = np.minimum(x.astype(int), k - 2)
    u = x - i
    u = u * u * (3 - 2 * u)
    return lo + (hi - lo) * (pts[i] * (1 - u) + pts[i + 1] * u)


# ---------- sources ----------
def sine(sec, f, phase=0.0):
    f = np.broadcast_to(np.asarray(f, float), (ns(sec),))
    return np.sin(2 * np.pi * np.cumsum(f) / SR + phase)


def saw(sec, f, harmonics=40, rolloff=1.0):
    """Band-limited saw. Higher rolloff = darker."""
    f = np.broadcast_to(np.asarray(f, float), (ns(sec),))
    ph = 2 * np.pi * np.cumsum(f) / SR
    out = np.zeros(len(f))
    for k in range(1, harmonics + 1):
        ok = f * k < SR * 0.45
        if not ok.any():
            break
        out += ok * np.sin(k * ph) / k ** rolloff
    return out * 0.6


def fm(sec, f, ratio=2.0, index=2.0):
    """Two-operator FM. `index` can be an envelope array. Good for bells and glass."""
    n = ns(sec)
    f = np.broadcast_to(np.asarray(f, float), (n,))
    ph = 2 * np.pi * np.cumsum(f) / SR
    return np.sin(ph + index * np.sin(ratio * ph))


def noise(sec, rng, color="white"):
    """white = hiss, pink = natural/balanced, brown = rumble."""
    n = ns(sec)
    x = rng.standard_normal(n)
    if color != "white":
        X = np.fft.rfft(x)
        fr = np.maximum(np.fft.rfftfreq(n, 1 / SR), 20)
        X /= fr ** (0.5 if color == "pink" else 1.0)
        x = np.fft.irfft(X, n)
    return x / (np.std(x) + 1e-12) * 0.3


def modal(sec, freqs, t60s, amps, rng=None):
    """Sum of decaying resonances: struck wood, metal, glass, plastic.
    Inharmonic freqs sound physical, harmonic ones sound musical."""
    t = tt(sec)
    out = np.zeros(len(t))
    for f, d, a in zip(freqs, t60s, amps):
        if f < SR * 0.45:
            ph = rng.uniform(0, 2 * np.pi) if rng is not None else 0
            out += a * np.sin(2 * np.pi * f * t + ph) * np.exp(-6.908 * t / d)
    return out * np.minimum(1, t / 0.0005)


# ---------- filters ----------
def _filt(x, fc, kind, order):
    fc = np.clip(np.asarray(fc, float), 10, SR * 0.49)
    return signal.sosfilt(signal.butter(order, fc, kind, fs=SR, output="sos"), x, axis=0)


def lowpass(x, fc, order=2):
    return _filt(x, fc, "lowpass", order)


def highpass(x, fc, order=2):
    return _filt(x, fc, "highpass", order)


def bandpass(x, lo, hi, order=2):
    return _filt(x, [lo, hi], "bandpass", order)


def sweep(x, f, width=1.0, floor=0.0):
    """Moving band-pass on a mono signal: centre follows `f` (Hz curve).
    width is in octaves (0.3 = whistly, 1.5 = airy). The core of whooshes and wind."""
    n = len(x)
    f = np.broadcast_to(np.asarray(f, float), (n,))
    size, hop = 1024, 256
    _, _, Z = signal.stft(x, SR, nperseg=size, noverlap=size - hop)
    fr = np.maximum(np.fft.rfftfreq(size, 1 / SR), 20)[:, None]
    fc = np.maximum(f[np.minimum(np.arange(Z.shape[1]) * hop, n - 1)], 25)[None, :]
    w = np.broadcast_to(np.asarray(width, float), (1,))
    mask = np.exp(-0.5 * (np.log2(fr / fc) / (w / 2)) ** 2)
    _, y = signal.istft(Z * (floor + (1 - floor) * mask), SR, nperseg=size, noverlap=size - hop)
    return fit(y, n)


# ---------- space, colour, assembly ----------
def fit(x, n):
    """Cut or zero-pad to n samples."""
    if len(x) >= n:
        return x[:n]
    return np.concatenate([x, np.zeros((n - len(x),) + x.shape[1:])])


def stereo(x, pan=0.0):
    """Mono to stereo, constant power. pan -1 (left) .. 1 (right), number or curve."""
    if x.ndim == 2:
        return x
    a = (np.broadcast_to(np.asarray(pan, float), (len(x),)) + 1) * np.pi / 4
    return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2)


def reverb(x, rng, t60=1.0, mix=0.25, dark=4000, predelay=0.01):
    """Stereo reverb, same length as the input. t60: 0.2 = box, 0.6 = room, 2.5 = hall."""
    n = len(x)
    dry = stereo(x)
    m = ns(min(t60 * 1.1, 8))
    ir = rng.standard_normal((m, 2)) * np.exp(-6.908 * np.arange(m) / SR / t60)[:, None]
    ir = highpass(lowpass(ir, dark, 1), 120, 1)
    ir /= np.sqrt(np.sum(ir ** 2, 0)) + 1e-12
    wet = signal.fftconvolve(dry, ir, axes=0)
    wet = fit(np.concatenate([np.zeros((ns(predelay), 2)), wet]), n)
    return dry * (1 - mix) + wet * mix


def drive(x, amount=2.0):
    """Soft saturation. Adds harmonics, so bass stays audible on small speakers."""
    p = np.max(np.abs(x)) + 1e-12
    return np.tanh(x / p * amount) / np.tanh(amount) * p


def norm(x, peak=1.0):
    return x / (np.max(np.abs(x)) + 1e-12) * peak


def fade(x, fin=0.0, fout=0.0):
    x = x.copy()
    sh = (-1,) + (1,) * (x.ndim - 1)
    if fin > 0:
        k = min(ns(fin), len(x))
        x[:k] *= (0.5 - 0.5 * np.cos(np.linspace(0, np.pi, k))).reshape(sh)
    if fout > 0:
        k = min(ns(fout), len(x))
        x[-k:] *= (0.5 + 0.5 * np.cos(np.linspace(0, np.pi, k))).reshape(sh)
    return x


def place(buf, x, at, gain=1.0, pan=0.0):
    """Mix x into the stereo buffer `buf` at `at` seconds, in place."""
    i = int(at * SR)
    if i >= len(buf) or i < 0:
        return buf
    s = stereo(x, pan)[: len(buf) - i]
    buf[i:i + len(s)] += s * gain
    return buf


def silence(sec):
    return np.zeros((ns(sec), 2))


def seamless(x, xfade):
    """Turn a (d + xfade)-second signal into a d-second loop with no seam."""
    k = min(ns(xfade), len(x) // 2)
    u = np.linspace(0, np.pi / 2, k)[:, None]
    body = x[: len(x) - k].copy()
    body[:k] = body[:k] * np.sin(u) + x[len(x) - k:] * np.cos(u)
    return body


# ---------- measuring ----------
def lufs(x):
    """Integrated loudness, BS.1770 style. Short sounds are measured as one block."""
    x = stereo(x)

    def shelf(g, q, fc, high):
        A, w = 10 ** (g / 40), 2 * np.pi * fc / SR
        al, c = np.sin(w) / (2 * q), np.cos(w)
        if high:
            s = 2 * np.sqrt(A) * al
            b = [A * ((A + 1) + (A - 1) * c + s), -2 * A * ((A - 1) + (A + 1) * c),
                 A * ((A + 1) + (A - 1) * c - s)]
            a = [(A + 1) - (A - 1) * c + s, 2 * ((A - 1) - (A + 1) * c), (A + 1) - (A - 1) * c - s]
        else:
            b, a = [(1 + c) / 2, -(1 + c), (1 + c) / 2], [1 + al, -2 * c, 1 - al]
        return np.array(b) / a[0], np.array(a) / a[0]

    for p in ((4.0, 1 / np.sqrt(2), 1500.0, True), (0, 0.5, 38.0, False)):
        x = signal.lfilter(*shelf(*p), x, axis=0)
    size, hop = ns(0.4), ns(0.1)
    if len(x) <= size:
        z = np.array([np.sum(np.mean(x ** 2, 0))])
    else:
        z = np.array([np.sum(np.mean(x[i:i + size] ** 2, 0)) for i in range(0, len(x) - size + 1, hop)])
    L = -0.691 + 10 * np.log10(z + 1e-12)
    keep = L > -70
    if not keep.any():
        return -120.0
    gate = -0.691 + 10 * np.log10(z[keep].mean()) - 10
    return float(-0.691 + 10 * np.log10(z[keep & (L > gate)].mean()))
