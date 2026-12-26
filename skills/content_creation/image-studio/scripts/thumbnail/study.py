"""Looks at public YouTube pages: which videos about a subject did far better than their channel usually does, and what their thumbnails look like.
Sends only the search words and channel names. Downloads small thumbnails, never a video."""
import re
import statistics
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from io import BytesIO

from PIL import Image


class Quiet:
    def debug(self, m): pass
    info = warning = error = debug


def flat(url, n):
    import yt_dlp
    o = {"quiet": True, "no_warnings": True, "skip_download": True, "extract_flat": True, "playlist_items": f"1:{n}", "cachedir": False, "socket_timeout": 20, "logger": Quiet()}
    with yt_dlp.YoutubeDL(o) as y:
        return [e for e in y.extract_info(url, download=False).get("entries") or [] if e]


def short(n):
    for size, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= size:
            return f"{n / size:.3g}{unit}"
    return str(int(n))


def thumb(v):
    """The picture that YouTube shows for a video; without the black bars of the 4:3 version."""
    for name in ("mqdefault", "hqdefault"):
        try:
            im = Image.open(BytesIO(urllib.request.urlopen(f"https://i.ytimg.com/vi/{v['id']}/{name}.jpg", timeout=15).read())).convert("RGB")
        except OSError:
            continue
        return im.crop((0, 45, 480, 315)) if im.size == (480, 360) else im
    return None


def uploads(home, n=45):
    """Settled long videos of a channel with x, how many times its usual views each has."""
    try:
        got = flat(home.rstrip("/") + "/videos", n)
    except Exception:
        return []
    vs = [{"id": e["id"], "title": e.get("title") or "", "views": e["view_count"], "seconds": e.get("duration") or 0} for e in got if e.get("view_count")]
    if len(vs) < 6:
        return []
    usual = statistics.median(v["views"] for v in vs[2:])            # the newest are still growing
    return [{**v, "x": v["views"] / max(1, usual), "usual": usual} for v in vs]


def same(a, b):
    """Whether two titles are of the same video."""
    a, b = (set(re.findall(r"\w+", t.lower())) for t in (a, b))
    return len(a & b) >= .8 * max(len(a), len(b), 1)


SMALL = 5000                                 # usual views; YouTube does not tell the number of subscribers here


def study(queries, title="", limit=12, small=False):
    """[(outlier, an ordinary video of the same channel)], strongest first; and the searches that failed. The user's own video, by its title, is left out.
    small: only channels with few usual views; what works for them does not rest on a name everybody knows."""
    n = 80 if small else 40

    def ask(q):
        try:
            return flat(f"ytsearch{n}:{q}", n)
        except Exception as e:
            return str(e)[:120]
    with ThreadPoolExecutor(3) as pool:
        got = list(pool.map(ask, queries))
    failed, hits = [f"{q}: {g}" for q, g in zip(queries, got) if isinstance(g, str)], {}
    for g in got:
        for rank, e in enumerate(g if isinstance(g, list) else []):
            e["rank"] = rank
            if e.get("view_count") and (e.get("duration") or 0) > 180 and e.get("channel_url") and not same(e.get("title") or "", title):
                hits.setdefault(e["id"], e)
    top = sorted(hits.values(), key=lambda e: -e["view_count"])
    top = [e for e in top if 2000 <= e["view_count"] <= 1_000_000][:110] if small else top[:60]
    homes = list(dict.fromkeys(e["channel_url"] for e in top))
    with ThreadPoolExecutor(12 if small else 8) as pool:
        known = dict(zip(homes, pool.map(uploads, homes)))
    out, seen = [], {}
    for e in top:
        vs = known[e["channel_url"]]
        if not vs or small and not 50 <= vs[0]["usual"] <= SMALL:
            continue
        x = e["view_count"] / max(1, vs[0]["usual"])
        seen[e["channel_url"]] = seen.get(e["channel_url"], 0) + (x >= 3)
        if x < 3 or e["view_count"] < (2000 if small else 5000) or seen[e["channel_url"]] > 2:
            continue
        plain = [v for v in vs if .4 <= v["x"] <= 1.4 and v["id"] != e["id"] and v["seconds"] > 180]
        out.append(({"id": e["id"], "title": e["title"], "views": e["view_count"], "x": x, "channel": e.get("channel") or "", "rank": e["rank"]}, plain[seen[e["channel_url"]] % len(plain)] if plain else None))
    return sorted(out, key=lambda p: -p[0]["x"])[:limit], failed


def channel(name):
    """The newest videos of a channel. name: @handle or a link."""
    if not re.match(r"https://(www\.)?youtube\.com/", name):
        name = "https://www.youtube.com/" + urllib.parse.quote(name if name.startswith("@") else "@" + name, safe="@")
    return uploads(re.sub(r"/(videos|featured|shorts)/?$", "", name))
