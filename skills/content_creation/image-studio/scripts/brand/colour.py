"""Colour sums: contrast, even steps of light (OKLCH), colour-blind views. Standard library only."""
import math, re

NAMES = {"white": "#ffffff", "black": "#000000", "red": "#ff0000", "blue": "#0000ff", "green": "#008000", "yellow": "#ffff00",
         "orange": "#ffa500", "purple": "#800080", "gray": "#808080", "grey": "#808080"}
# how a viewer without one kind of cone sees linear RGB (Machado, Oliveira, Fernandes 2009, full strength)
BLIND = {"red-blind": ((.152286, 1.052583, -.204868), (.114503, .786281, .099216), (-.003882, -.048116, 1.051998)),
         "green-blind": ((.367322, .860646, -.227968), (.280085, .672501, .047413), (-.01182, .04294, .968881)),
         "blue-blind": ((1.255528, -.076749, -.178779), (-.078411, .930809, .147602), (.004733, .691367, .3039))}


def parse(text):
    """'#rgb', '#rrggbb(aa)', 'rgb(1,2,3)' or a basic name -> '#rrggbb', else None."""
    t = str(text).strip().strip("\"'").lower()
    t = NAMES.get(t, t)
    if re.fullmatch(r"#[0-9a-f]{3,4}", t):
        return "#" + "".join(c * 2 for c in t[1:4])
    if re.fullmatch(r"#[0-9a-f]{6}([0-9a-f]{2})?", t):
        return t[:7]
    m = re.fullmatch(r"rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+).*\)", t)
    if m:
        return "#" + "".join(f"{min(255, round(float(v))):02x}" for v in m.groups())
    m = re.fullmatch(r"oklch\(\s*([\d.]+)(%?)\s+([\d.]+)\s+([\d.]+).*\)", t)
    if m:
        return from_lch(float(m[1]) / (100 if m[2] else 1), float(m[3]), float(m[4]))
    return None


def rgb(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def hexa(r, g, b):
    return "#" + "".join(f"{max(0, min(255, round(v))):02x}" for v in (r, g, b))


def lin(v):
    v /= 255
    return v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4


def unlin(v):
    v = max(0, min(1, v))
    return 255 * (12.92 * v if v <= .0031308 else 1.055 * v ** (1 / 2.4) - .055)


def luminance(h):
    r, g, b = map(lin, rgb(h))
    return .2126 * r + .7152 * g + .0722 * b


def contrast(a, b):
    x, y = sorted((luminance(a), luminance(b)))
    return (y + .05) / (x + .05)


def lab_of(r, g, b):
    c = lambda v: math.copysign(abs(v) ** (1 / 3), v)
    l, m, s = (c(.4122214708 * r + .5363325363 * g + .0514459929 * b), c(.2119034982 * r + .6806995451 * g + .1073969566 * b),
               c(.0883024619 * r + .2817188376 * g + .6299787005 * b))
    return (.2104542553 * l + .793617785 * m - .0040720468 * s, 1.9779984951 * l - 2.428592205 * m + .4505937099 * s,
            .0259040371 * l + .7827717662 * m - .808675766 * s)


def lab(h):
    return lab_of(*map(lin, rgb(h)))


def lch(h):
    l, a, b = lab(h)
    return l, math.hypot(a, b), math.degrees(math.atan2(b, a)) % 360


def raw(l, c, h):
    a, b = c * math.cos(math.radians(h)), c * math.sin(math.radians(h))
    x, y, z = (l + .3963377774 * a + .2158037573 * b) ** 3, (l - .1055613458 * a - .0638541728 * b) ** 3, (l - .0894841775 * a - 1.291485548 * b) ** 3
    return (4.0767416621 * x - 3.3077115913 * y + .2309699292 * z, -1.2684380046 * x + 2.6097574011 * y - .3413193965 * z,
            -.0041960863 * x - .7034186147 * y + 1.707614701 * z)


def from_lch(l, c, h):
    """Nearest colour a screen can show: keeps lightness and hue, gives up strength."""
    l = max(0, min(1, l))
    for _ in range(60):
        v = raw(l, c, h)
        if all(-.0005 <= x <= 1.0005 for x in v) or c < .001:
            break
        c *= .95
    return hexa(*map(unlin, v))


def gap(a, b):
    """How different two colours look. Under .02 nobody sees it; .1 is clearly another colour."""
    return math.dist(lab(a), lab(b))


def seen(h, kind):
    v = tuple(map(lin, rgb(h)))
    return hexa(*(unlin(sum(k * x for k, x in zip(row, v))) for row in BLIND[kind]))


def readable(colour, ground, need=4.5):
    """The nearest tone of this colour that is readable on the ground. The same colour when it already is."""
    if contrast(colour, ground) >= need:
        return colour
    l, c, h = lch(colour)
    step = -.01 if luminance(ground) > .18 else .01
    while 0 <= l <= 1:
        l += step
        new = from_lch(l, c, h)
        if contrast(new, ground) >= need:
            return new
    return "#000000" if step < 0 else "#ffffff"


def on(ground):
    """Near-black or near-white in the ground's own hue, whichever reads better."""
    _, c, h = lch(ground)
    a, b = from_lch(.17, min(c, .03), h), from_lch(.985, min(c, .01), h)
    best = max((a, b), key=lambda x: contrast(x, ground))
    return best if contrast(best, ground) >= 4.5 else max(("#ffffff", "#000000"), key=lambda x: contrast(x, ground))


WORDS = [(20, "pink red"), (45, "red to orange"), (75, "orange"), (100, "yellow"), (125, "lime"), (160, "green"), (195, "teal"),
         (230, "sky blue"), (265, "blue"), (295, "indigo or violet"), (330, "purple"), (355, "pink"), (361, "pink red")]


def describe(h):
    l, c, hue = lch(h)
    light = "very dark" if l < .3 else "dark" if l < .47 else "mid" if l < .68 else "light" if l < .87 else "very light"
    if c < .02:
        return f"{light} neutral"
    return f"{light} {'soft ' if c < .07 else 'strong ' if c > .17 else ''}{next(w for top, w in WORDS if hue < top)}"
