"""Preset sounds. Each is fn(d, rng, **params) and returns d seconds of mono or stereo.

`pitch` multiplies frequencies (2 = octave up). `bright` multiplies filter cutoffs.
"""
from scipy import fft
from dsp import *

PRESETS = {}


def preset(cat, dur, about, loop=False):
    def deco(fn):
        import inspect
        params = {k: p.default for k, p in list(inspect.signature(fn).parameters.items())[2:]}
        PRESETS[fn.__name__] = dict(fn=fn, cat=cat, dur=dur, about=about, loop=loop, params=params)
        return fn
    return deco


# ================= UI =================
@preset("ui", 0.06, "Crisp button click")
def click(d, rng, pitch=1.0, bright=1.0):
    body = modal(d, np.array([1850, 3100, 5200]) * pitch, [.03, .018, .01], [1, .5, .3])
    tick = highpass(noise(d, rng), 3000 * bright) * decay(d, .008, .0002)
    return body * .6 + tick * 1.2


@preset("ui", 0.1, "Soft, low tap for keys and list items")
def tap(d, rng, pitch=1.0, bright=1.0):
    f = curve(d, [(0, 520 * pitch), (.3, 300 * pitch), (1, 280 * pitch)], log=True)
    return sine(d, f) * decay(d, .07, .001) + lowpass(noise(d, rng), 2500 * bright) * decay(d, .015) * .5


@preset("ui", 0.12, "Bubble pop")
def pop(d, rng, pitch=1.0, bright=1.0):
    f = curve(d, [(0, 320 * pitch), (.35, 1100 * pitch), (1, 1300 * pitch)], log=True)
    return sine(d, f) * decay(d, .09, .003) + highpass(noise(d, rng), 4000 * bright) * decay(d, .006) * .3


def _two_tick(d, rng, f1, f2, bright):
    out = silence(d)
    for at, f, g in ((0, f1, .7), (d * .35, f2, 1)):
        s = modal(.09, [f, f * 2.76], [.07, .03], [1, .3]) + highpass(noise(.09, rng), 3500 * bright) * decay(.09, .006) * .5
        place(out, s, at, g)
    return out


@preset("ui", 0.16, "Switch on: two ticks rising")
def toggle_on(d, rng, pitch=1.0, bright=1.0):
    return _two_tick(d, rng, 900 * pitch, 1350 * pitch, bright)


@preset("ui", 0.16, "Switch off: two ticks falling")
def toggle_off(d, rng, pitch=1.0, bright=1.0):
    return _two_tick(d, rng, 1350 * pitch, 900 * pitch, bright)


def _bell(sec, f, bright, t60):
    x = fm(sec, f, 3.0, 1.1 * bright * decay(sec, t60 * .35)) + .35 * sine(sec, f * 2) * decay(sec, t60 * .5)
    return x * decay(sec, t60, .002)


def _notes(d, rng, base, semis, step, bright, t60, mix=.18):
    out = silence(d)
    for i, s in enumerate(semis):
        at = i * step
        if at < d:
            place(out, _bell(d - at, base * 2 ** (s / 12), bright, t60), at, 1, (-.2, .2)[i % 2])
    return reverb(out, rng, .7, mix, 6000)


@preset("ui", 0.9, "Two-note bell for messages and alerts")
def notification(d, rng, pitch=1.0, bright=1.0):
    return _notes(d, rng, 784 * pitch, [0, 5], .11 * min(1, d / .6), bright, d * .8)


@preset("ui", 1.0, "Rising major arpeggio: done, saved, paid")
def success(d, rng, pitch=1.0, bright=1.0):
    return _notes(d, rng, 523.25 * pitch, [0, 4, 7, 12], .075 * min(1, d / .6), bright, d * .75)


@preset("ui", 0.4, "Low double buzz: failed, invalid")
def error(d, rng, pitch=1.0, bright=1.0):
    out = silence(d)
    seg = d * .42
    for at in (0, d * .48):
        s = saw(seg, 155 * pitch, 24) + saw(seg, 164 * pitch, 24)
        place(out, fade(lowpass(s, 1500 * bright), .005, seg * .4), at, .5)
    return out


@preset("ui", 0.6, "Three equal beeps that ask for attention")
def warning(d, rng, pitch=1.0, bright=1.0):
    out = silence(d)
    seg = d * .22
    for i in range(3):
        s = lowpass(saw(seg, 880 * pitch, 8, 1.6), 5000 * bright)
        place(out, fade(s, .004, seg * .35), i * d / 3, .6)
    return out


@preset("ui", 0.25, "Light air swipe for page and card changes")
def swipe(d, rng, pitch=1.0, bright=1.0):
    f = curve(d, [(0, 1200 * bright), (.6, 5000 * bright), (1, 3500 * bright)], log=True)
    env = curve(d, [(0, 0), (.45, 1), (1, 0)]) ** 2
    return stereo(sweep(noise(d, rng), f, 1.4) * env, np.linspace(-.5, .5, ns(d)))


# ================= CINEMATIC =================
@preset("cinematic", 0.9, "Fast pass-by. peak = where it is loudest (0..1); direction 1 = left to right, -1 = reverse, 0 = centre")
def whoosh(d, rng, pitch=1.0, bright=1.0, peak=0.5, direction=1.0, body=0.5):
    p = float(np.clip(peak, .05, .95))
    f = curve(d, [(0, 250 * bright), (p, 2600 * bright), (1, 350 * bright)], log=True)
    env = curve(d, [(0, 0), (p, 1), (1, 0)]) ** 2.2
    air = sweep(noise(d, rng), f, 1.8)
    low = sweep(noise(d, rng, "pink"), f * .22 * pitch, 1.2)
    flutter = .8 + .2 * drift(d, rng, 25)
    x = (norm(air) + body * norm(low)) * env * flutter
    return reverb(stereo(x, np.linspace(-.8, .8, ns(d)) * direction), rng, .8, .15)


@preset("cinematic", 4.0, "Tension build that cuts off at the end")
def riser(d, rng, pitch=1.0, bright=1.0, octaves=2.0):
    u = np.linspace(0, 1, ns(d))
    f = 110 * pitch * 2 ** (octaves * u ** 1.5)
    tone = sum(saw(d, f * r, 18, 1.2) for r in (1, 1.007, 1.5, .5)) / 4
    tone = sweep(tone, curve(d, [(0, 250), (1, 4500 * bright)], log=True), 3)
    air = sweep(noise(d, rng), curve(d, [(0, 500), (1, 7500 * bright)], log=True), 1.3)
    rate = curve(d, [(0, 3), (1, 18)])
    trem = 1 - .45 * u * (.5 + .5 * sine(d, rate))
    x = (norm(tone) * .7 + norm(air) * .7 * u) * trem * (.03 + .97 * u ** 2)
    return fade(reverb(x, rng, 1.6, .25), .02, .012)


@preset("cinematic", 3.0, "Trailer hit: sub boom, crack and hall tail")
def impact(d, rng, pitch=1.0, bright=1.0, size=1.0):
    f = 38 * pitch + 95 * pitch * np.exp(-tt(d) * 16)
    boom = drive(sine(d, f) * decay(d, 1.7 * size, .002), 5) * .55
    thud = lowpass(noise(d, rng, "pink"), 420 * bright) * decay(d, .5 * size) * 4
    crack = bandpass(noise(d, rng), 900, min(7000 * bright, 20000)) * decay(d, .22, .0005) * 2.6
    metal = modal(d, rng.uniform(180, 1500, 9) * pitch, rng.uniform(.4, 1.6, 9) * size, rng.uniform(.05, .14, 9), rng)
    return reverb(boom + thud + crack + metal, rng, 2.8 * size, .45, 3500 * bright)


@preset("cinematic", 3.5, "Huge distorted brass blast")
def braam(d, rng, pitch=1.0, bright=1.0):
    x = 0
    for r, det in ((1, 0), (1, .13), (1, -.11), (2, .2), (1.5, -.17), (.5, 0)):
        x = x + saw(d, 55 * pitch * r + det * 2 + .25 * np.sin(2 * np.pi * 4.5 * tt(d)), 60, .95)
    f = curve(d, [(0, 300), (.09, 2600 * bright), (.45, 1100 * bright), (1, 250)], log=True)
    x = drive(sweep(x, f * .5, 4.5), 3)
    env = curve(d, [(0, 0), (.03, 1), (.4, .8), (1, 0)])
    return reverb(x * env, rng, 2.5, .3, 3000)


@preset("cinematic", 2.5, "Falling bass drop")
def sub_drop(d, rng, pitch=1.0, bright=1.0):
    f = curve(d, [(0, 130 * pitch), (.35, 58 * pitch), (1, 30 * pitch)], log=True)
    x = drive(sine(d, f), 4) + .35 * sweep(saw(d, f * 2, 20), f * 5, 2.5)
    return lowpass(x, 1200 * bright) * curve(d, [(0, 0), (.01, 1), (.5, .8), (1, 0)])


@preset("cinematic", 0.7, "Digital stutter for cuts and logo glitches")
def glitch(d, rng, pitch=1.0, bright=1.0, density=22.0):
    out = silence(d)
    t = 0.0
    while t < d * .92:
        L = float(rng.choice([.012, .02, .03, .05, .08]))
        k = rng.integers(4)
        if k == 0:
            s = np.sign(sine(L, rng.uniform(80, 1800) * pitch)) * .5
        elif k == 1:
            hold = int(rng.integers(4, 30))
            s = np.repeat(noise(L, rng)[::hold], hold)[:ns(L)] * 1.6
        elif k == 2:
            s = sine(L, curve(L, [(0, 4000 * pitch), (1, 200 * pitch)], log=True)) * .8
        else:
            s = np.tile(noise(L / 6, rng), 6) * 1.6
        s = fade(lowpass(np.round(s * 8) / 8, min(9000 * bright, 20000)), .0008, .0008)
        for r in range(int(rng.integers(1, 4))):
            place(out, s, t + r * L, rng.uniform(.4, 1), rng.uniform(-.8, .8))
        t += max(L, rng.exponential(1 / density))
    return out


@preset("cinematic", 2.0, "Reversed swell that sucks into a cut")
def reverse_swell(d, rng, pitch=1.0, bright=1.0):
    x = modal(d, np.array([110, 165, 220, 331, 442, 663, 1108]) * pitch, np.full(7, d * .9), [1, .7, .6, .4, .3, .2, .1], rng)
    x = norm(x) + highpass(noise(d, rng), 2500 * bright) * decay(d, d * .8) * .8
    return fade(reverb(x, rng, 1.5, .4)[::-1], d * .15, .008)


@preset("cinematic", 2.5, "Magical sparkle")
def shimmer(d, rng, pitch=1.0, bright=1.0, density=16.0):
    out = silence(d)
    scale = np.array([0, 2, 4, 7, 9, 12, 14, 16, 19, 21, 24])
    for i in range(int(density * d * .6)):
        at = rng.uniform(0, d * .65)
        f = 1046.5 * pitch * 2 ** (rng.choice(scale) / 12)
        place(out, _bell(.7, f, .6 * bright, .5), at, rng.uniform(.15, .6), rng.uniform(-.9, .9))
    return reverb(out, rng, 2.0, .4, 9000)


# ================= FOLEY =================
SURFACES = {  # body Hz, body decay, grit low, grit high, grit decay, grains
    "wood": (170, .09, 500, 3000, .05, 3), "concrete": (110, .05, 1200, 6500, .05, 7),
    "gravel": (90, .05, 1500, 9000, .16, 45), "grass": (80, .06, 2200, 9500, .17, 22),
    "snow": (95, .07, 700, 4200, .2, 60), "metal": (240, .3, 900, 7000, .07, 5)}


def _step(rng, surface, pitch, bright):
    fb, tb, lo, hi, tg, grains = SURFACES[surface]
    L = .4
    out = np.zeros(ns(L))
    for at, g in ((0, 1.0), (rng.uniform(.07, .1), .5)):  # heel, then toe
        n = L - at
        f = fb * pitch * rng.uniform(.92, 1.08)
        ring = [tb, tb * .8, tb * .6]
        s = modal(n, [f, f * 2.3, f * 3.9], ring, [1, .4, .2], rng) * .8
        s += lowpass(noise(n, rng), 300) * decay(n, .05) * 1.5
        grit = np.zeros(ns(n))
        for _ in range(grains):
            i = int(min(rng.exponential(tg * .4), n * .7) * SR)
            k = min(ns(rng.uniform(.003, .012)), len(grit) - i)
            grit[i:i + k] += rng.standard_normal(k) * np.hanning(k) * rng.uniform(.2, 1)
        s += bandpass(grit, lo, min(hi * bright, 20000)) * .7 / np.sqrt(max(grains, 1) / 6)
        i = int(at * SR)
        out[i:i + len(s)] += (s * g)[:len(out) - i]
    return out


@preset("foley", 3.0, "Walking. surface: wood, concrete, gravel, grass, snow, metal; bpm = steps per minute")
def footsteps(d, rng, pitch=1.0, bright=1.0, surface="wood", bpm=110.0):
    if surface not in SURFACES:
        raise ValueError(f"surface must be one of: {', '.join(SURFACES)}")
    out = silence(d)
    gap, t, i = 60 / bpm, .02, 0
    while t < d - .15:
        place(out, _step(rng, surface, pitch * (1, .95)[i % 2], bright), t, rng.uniform(.8, 1), (-.12, .12)[i % 2])
        t += gap * rng.uniform(.97, 1.03)
        i += 1
    return reverb(out, rng, .35, .1)


@preset("foley", 0.65, "Wooden door shutting with latch click")
def door_close(d, rng, pitch=1.0, bright=1.0):
    out = silence(d)
    fs = np.array([88, 134, 205, 310, 470, 720]) * pitch * rng.uniform(.96, 1.04, 6)
    slam = modal(d, fs, [.3, .24, .18, .13, .09, .06], [.6, .8, .8, .7, .5, .35], rng) * .8
    slam += lowpass(noise(d, rng), 1400 * bright) * decay(d, .09) * 3
    place(out, slam, .06)
    for at, g in ((.03, .35), (.105, .5)):
        latch = modal(.12, np.array([1450, 2380, 3900, 5600]) * pitch, [.04, .03, .02, .015], [1, .7, .5, .3], rng)
        place(out, latch, at, g * .5)
    return reverb(out, rng, .6, .2)


@preset("foley", 1.8, "Creaking hinge")
def door_creak(d, rng, pitch=1.0, bright=1.0):
    # stick-slip friction: a pulse train with an unsteady rate exciting wood and metal modes
    rate = drift(d, rng, 3.5, 35, 150) * pitch * curve(d, [(0, .7), (.5, 1.2), (1, .6)])
    ph = np.cumsum(rate * (1 + .12 * rng.standard_normal(ns(d)))) / SR
    pulses = np.diff(np.floor(ph), prepend=0) * rng.uniform(.5, 1, ns(d))
    out = 0
    for f, q, g in ((430, 14, .8), (790, 18, 1), (1340, 22, .8), (2150, 22, .5), (3300 * bright, 20, .3)):
        b, a = signal.iirpeak(min(f * pitch, 18000), q, fs=SR)
        out = out + signal.lfilter(b, a, pulses) * g
    env = curve(d, [(0, 0), (.08, .8), (.6, 1), (1, 0)]) * drift(d, rng, 6, .35, 1)
    return reverb(norm(out) * env, rng, .6, .18)


@preset("foley", 1.0, "Knuckles on a wooden door. count = number of knocks")
def knock(d, rng, pitch=1.0, bright=1.0, count=3):
    out = silence(d)
    for i in range(int(count)):
        fs = np.array([165, 290, 470, 820, 1300]) * pitch * rng.uniform(.98, 1.02, 5)
        s = modal(.3, fs, [.12, .1, .07, .04, .025], [1, .9, .6, .4, .25], rng)
        s += bandpass(noise(.3, rng), 400, min(3500 * bright, 20000)) * decay(.3, .015) * 1.2
        place(out, s, .01 + i * min(.19, (d - .2) / count), rng.uniform(.8, 1))
    return reverb(out, rng, .5, .15)


@preset("foley", 0.6, "Single water drop")
def drip(d, rng, pitch=1.0, bright=1.0):
    f = pitch * (950 + 1300 * (1 - np.exp(-tt(d) * 32)))
    x = sine(d, f) * decay(d, .1, .002) + highpass(noise(d, rng), 5000 * bright) * decay(d, .005) * .25
    return reverb(x, rng, 1.2, .3, 6000)


# ================= AMBIENT (loopable) =================
def _drops(d, rng, rate, lo, hi, tmin, tmax):
    """Many tiny random ticks in stereo."""
    out = silence(d)
    for _ in range(int(rng.poisson(rate * d))):
        L = rng.uniform(tmin, tmax)
        s = sine(L * 3, rng.uniform(lo, hi)) * decay(L * 3, L * 2, .0004)
        place(out, s, rng.uniform(0, d), rng.pareto(2.5) * .3 + .05, rng.uniform(-1, 1))
    return out


def _wide(d, rng, color="white"):
    a, b = noise(d, rng, color), noise(d, rng, color)
    return np.stack([a + .3 * b, b + .3 * a], 1)


@preset("ambient", 10.0, "Rain. intensity 0 = drizzle, 1 = downpour", loop=True)
def rain(d, rng, pitch=1.0, bright=1.0, intensity=0.5):
    q = float(np.clip(intensity, 0, 1))
    hiss = bandpass(_wide(d, rng), 900, min(11000 * bright, 20000), 1) * (.12 + .5 * q)
    low = bandpass(_wide(d, rng, "pink"), 150, 900, 1) * (.04 + .4 * q)
    drops = _drops(d, rng, 90 + 160 * q, 1400 * pitch, 7500 * pitch, .002, .009)
    return (hiss + low) * drift(d, rng, .5, .85, 1)[:, None] + drops * (.35 - .1 * q)


@preset("ambient", 12.0, "Wind. gusts 0..1 = how much it moves; howl 0..1 = whistling tone", loop=True)
def wind(d, rng, pitch=1.0, bright=1.0, gusts=0.6, howl=0.35):
    g = drift(d, rng, .45, 1 - gusts * .85, 1) * drift(d, rng, 1.6, .75, 1)
    out = []
    for _ in range(2):
        f = (180 + 650 * g ** 1.5) * bright
        base = norm(sweep(noise(d, rng, "pink"), f, 2.6))
        tone = norm(sweep(noise(d, rng), (380 + 420 * g) * pitch, .16)) * g ** 3
        out.append((base + tone * howl) * g ** 2.2)
    a, b = out
    return np.stack([a * .85 + b * .3, b * .85 + a * .3], 1)


@preset("ambient", 14.0, "Waves on a beach. period = seconds per wave", loop=True)
def ocean(d, rng, pitch=1.0, bright=1.0, period=7.0):
    out = bandpass(_wide(d, rng, "brown"), 60, 500, 1) * .35
    k = max(1, round(d / period))
    for i in range(-1, k + 1):
        L = period * rng.uniform(1.2, 1.5)
        env = curve(L, [(0, 0), (.38, .75), (.45, 1), (.6, .45), (1, 0)]) ** 1.6
        f = curve(L, [(0, 350), (.42, 1500 * bright), (.6, 3200 * bright), (1, 5000 * bright)], log=True)
        w = np.stack([sweep(noise(L, rng, "pink"), f, 3.2) for _ in range(2)], 1) * env[:, None]
        at = i * d / k + rng.uniform(0, .12) * period
        if at < 0:
            w, at = w[int(-at * SR):], 0
        place(out, w, at, rng.uniform(.75, 1) * 1.6)
    return out


@preset("ambient", 10.0, "Campfire. crackle = pops per second", loop=True)
def fire(d, rng, pitch=1.0, bright=1.0, crackle=9.0):
    roar = bandpass(_wide(d, rng, "brown"), 50, 480 * bright, 1) * drift(d, rng, 5, .55, 1)[:, None] * .5
    hiss = bandpass(_wide(d, rng), 2500, 9000, 1) * drift(d, rng, 2, .1, 1)[:, None] * .06
    pops = silence(d)
    for _ in range(int(rng.poisson(crackle * d))):
        t, pan = rng.uniform(0, d), rng.uniform(-.7, .7)
        for _ in range(int(rng.integers(1, 5))):
            L = rng.uniform(.002, .014)
            s = bandpass(noise(.04, rng), rng.uniform(500, 1800), rng.uniform(3500, 11000)) * decay(.04, L, .0002)
            place(pops, s, t, min(rng.pareto(2) * .5 + .15, 3), pan)
            t += rng.exponential(.025)
    return highpass(roar, 90, 1) + hiss * 1.5 + pops


@preset("ambient", 10.0, "Small stream with bubbles", loop=True)
def stream(d, rng, pitch=1.0, bright=1.0):
    out = bandpass(_wide(d, rng, "pink"), 350, min(5000 * bright, 20000), 1) * drift(d, rng, 3, .7, 1)[:, None] * .3
    for _ in range(int(rng.poisson(75 * d))):
        L = rng.uniform(.015, .06)
        f0 = rng.uniform(380, 1700) * pitch
        s = sine(L, np.linspace(f0, f0 * rng.uniform(1.05, 1.5), ns(L))) * np.hanning(ns(L))
        place(out, s, rng.uniform(0, d), rng.uniform(.03, .2), rng.uniform(-.9, .9))
    return out


def _bolt(rng, start, heading, length, step=3.0):
    """Crooked lightning channel: a 3-D path with bends at large and small scales."""
    n = int(length / step)
    dirs = np.tile(np.asarray(heading, float), (n, 1))
    for scale, amount in ((300, .55), (60, .5), (12, .45)):  # metres between bends, size of bend
        k = int(n * step / scale) + 2
        dirs += rng.normal(0, amount, (k, 3))[(np.arange(n) * step / scale).astype(int)]
    dirs /= np.linalg.norm(dirs, axis=1)[:, None]
    pts = np.asarray(start, float) + np.cumsum(dirs * step, 0)
    pts[:, 2] = np.abs(pts[:, 2])
    return pts, dirs


@preset("ambient", 12.0, "Thunder. distance 0 = overhead crack, 1 = far rumble; roll 0..1 = how long echoes keep rolling")
def thunder(d, rng, pitch=1.0, bright=1.0, distance=0.35, roll=0.5):
    # Every few metres of the bolt sends out a short shock (N-wave). They arrive spread over
    # seconds because the bolt is kilometres long: that spread is what makes claps and rumble.
    q = float(np.clip(distance, 0, 1))
    near = 120 * 45 ** q                                   # metres to the strike
    n = ns(d)
    trunk = _bolt(rng, (near, 0, 0), (0, 0, 1), 4200)
    paths = [(trunk, 1.0)]
    a = rng.uniform(0, 2 * np.pi)
    paths.append((_bolt(rng, trunk[0][-1], (np.cos(a), np.sin(a), .05), 5000), .8))  # inside the cloud
    for _ in range(int(rng.integers(4, 8))):               # side branches
        at = rng.integers(len(trunk[0]) // 8, len(trunk[0]))
        a = rng.uniform(0, 2 * np.pi)
        paths.append((_bolt(rng, trunk[0][at], (np.cos(a), np.sin(a), -.6), rng.uniform(300, 1400)), rng.uniform(.25, .6)))
    pos = np.concatenate([p[0] for p, _ in paths])
    dire = np.concatenate([p[1] for p, _ in paths])
    amp = np.concatenate([np.full(len(p[0]), g) for p, g in paths])
    r = np.linalg.norm(pos, axis=1)
    facing = np.abs(np.sum(pos * dire, 1)) / r             # 0 = side-on to us = loud clap
    amp = amp * (.12 + np.exp(-(facing / .35) ** 2)) / r * rng.uniform(.3, 1.2, len(r))
    pan = np.clip(pos[:, 1] / (np.hypot(pos[:, 0], pos[:, 1]) + 1), -1, 1) * .8
    t0 = (r - r.min()) / 343 + .02
    strokes = [(0, 1.0)]                                   # a flash is several strokes in one channel
    for _ in range(int(rng.integers(1, 4))):
        strokes.append((strokes[-1][0] + rng.uniform(.04, .11), rng.uniform(.25, .6)))

    nf = fft.next_fast_len(n + ns(.1), real=True)
    fr = np.fft.rfftfreq(nf, 1 / SR)
    edges = np.geomspace(r.min() * .999, r.max() * 1.001, 15)
    X = np.zeros((len(fr), 2), complex)
    for lo, hi in zip(edges[:-1], edges[1:]):
        sel = (r >= lo) & (r < hi)
        if not sel.any():
            continue
        km = r[sel].mean() / 1000
        air = 10 ** (-(4.5 * (fr / 1000 / bright) ** 1.4 * km) / 20)  # air eats treble with distance
        for w in (.0007, .0025, .007):                     # mixed shock lengths, longer when far
            pick = sel & (rng.integers(0, 3, len(r)) == 0)
            imp = np.zeros((nf, 2))
            for dt, g in strokes:
                at = ((t0[pick] + dt + rng.normal(0, .0015, pick.sum())) * SR).astype(int)
                ok = (at >= 0) & (at < n)
                ang = (pan[pick][ok] + 1) * np.pi / 4
                np.add.at(imp[:, 0], at[ok], amp[pick][ok] * g * np.cos(ang))
                np.add.at(imp[:, 1], at[ok], amp[pick][ok] * g * np.sin(ang))
            m = max(6, ns(w * (.5 + .8 * km ** .5) / pitch))
            wave = np.linspace(1, -1, m) / m ** .6      # keep short, bright shocks audible
            X += np.fft.rfft(imp, axis=0) * (np.fft.rfft(wave, nf) * air)[:, None]
    x = np.fft.irfft(X, nf, axis=0)[:n]

    # Echoes off hills and clouds: sparse, late, each darker than the last. Not a room reverb.
    m = ns(min(d, 2 + 5 * roll))
    ir = np.zeros((m, 2))
    for c in range(2):
        t = rng.uniform(.03, 1, 500) ** 1.5 * m / SR
        ir[(t * SR).astype(int) % m, c] += rng.normal(0, 1, 500) * np.exp(-t * (2.2 - 1.3 * roll))
    ir = .5 * lowpass(ir, 900 * bright, 1) + .5 * lowpass(ir, 220 * bright, 1)
    wet = signal.fftconvolve(x, ir, axes=0)[:n]
    x = x / np.sqrt(np.mean(x ** 2)) + wet / np.sqrt(np.mean(wet ** 2)) * (.25 + .4 * roll)

    x = highpass(x, 38, 2)
    # Ears and microphones compress the huge first crack; without this the rumble is lost.
    env = np.sqrt(np.maximum(lowpass(np.mean(x ** 2, 1), 4, 1), 0)) + 1e-3 * np.max(np.abs(x))
    x = x / env[:, None] ** .4
    end = np.linspace(0, 1, n)
    return drive(x, 1.5) * (1 - np.clip((end - .55) / .45, 0, 1) ** 1.5)[:, None]
