"""What a public link says about a video: views, channel size, most replayed moments, top comments, similar videos.

Reads public pages only and sends nothing except the link or the search words. Never downloads the video.
"""
import json
import re
import statistics
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

from repo_env import node_path

UNITS = {"thousand": 1e3, "million": 1e6, "billion": 1e9}
SHORT = re.compile(r'"accessibilityText":"((?:[^"\\]|\\.)*?), (No|[\d.,]+)( thousand| million| billion)? views?'
                   r'(?:, ((?:[^"\\]|\\.)*?ago))? - play Short"')


def short(n):
    if n is None:
        return "?"
    for size, unit in ((1e9, "B"), (1e6, "M"), (1e3, "K")):
        if n >= size:
            return f"{n / size:.3g}{unit}"
    return str(int(n))


def ydl(root, url, **options):
    import yt_dlp
    o = {"quiet": True, "no_warnings": True, "skip_download": True, "ignore_no_formats_error": True, "cachedir": False,
         "socket_timeout": 20, "logger": Quiet(), **options}
    if node_path(root):
        o["js_runtimes"] = {"node": {"path": str(node_path(root))}}
    with yt_dlp.YoutubeDL(o) as y:
        return y.extract_info(url, download=False)


class Quiet:
    def debug(self, m): pass
    info = warning = error = debug


def page(url):
    ask = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept-Language": "en-US,en", "Cookie": "SOCS=CAI"})
    return urllib.request.urlopen(ask, timeout=20).read()


def shorts_on(url):
    """[{title, views, age}] of the Shorts on a YouTube page; the page text has the views, yt-dlp does not."""
    out = {}
    for title, n, unit, age in SHORT.findall(page(url).decode("utf-8", "replace")):
        title = json.loads(f'"{title}"')
        views = 0 if n == "No" else float(n.replace(",", "")) * UNITS.get(unit.strip(), 1)
        out.setdefault((title, views), {"title": title, "views": views, "age": age})
    return list(out.values())


def video(root, url):
    x = ydl(root, url, getcomments=True,
            extractor_args={"youtube": {"max_comments": ["20", "20", "0", "0"], "comment_sort": ["top"]}})
    keep = ("id", "title", "description", "channel", "channel_url", "uploader_url", "channel_follower_count", "view_count",
            "like_count", "upload_date", "duration", "tags", "media_type", "heatmap", "chapters", "thumbnail", "webpage_url", "extractor_key")
    info = {k: x.get(k) for k in keep}
    seen = sorted(x.get("comments") or [], key=lambda c: -(c.get("like_count") or 0))
    info["comments"] = [{"likes": c.get("like_count") or 0, "text": " ".join((c.get("text") or "").split())} for c in seen]
    info["previews"] = [f for f in x.get("formats") or [] if str(f.get("format_id", "")).startswith("sb")]
    return info


def channel(root, info):
    """Other videos of the channel of the same kind (Shorts or long), newest first."""
    base = info.get("channel_url") or info.get("uploader_url")
    if not base or info.get("extractor_key") != "Youtube":
        return []
    if info.get("media_type") == "short":
        found = shorts_on(base + "/shorts?hl=en")
    else:
        found = [{"title": e.get("title"), "views": e.get("view_count"), "age": ""}
                 for e in ydl(root, base + "/videos", extract_flat=True, playlist_items="1:40")["entries"]]
    return [v for v in found if v["views"] is not None and v["title"] != info["title"]]


def judge(views, subscribers, others):
    """(verdict, multiple of the channel's median, explanation). An outlier did far better than its channel normally does."""
    usual = statistics.median(others) if len(others) >= 5 else None
    if not views or not (usual or subscribers):
        return "unknown", None, "views, subscribers or the channel's other videos are not known"
    parts, by_channel, by_size = [f"{short(views)} views"], None, None
    if usual:
        by_channel = views / max(usual, 1)
        parts.append(f"{by_channel:,.0f}x the median of the channel's other {len(others)} recent videos ({short(usual)})" if by_channel >= 2 else
                     f"{by_channel:.1f}x the median of the channel's other {len(others)} recent videos ({short(usual)})")
    if subscribers:
        by_size = views / subscribers
        parts.append(f"{by_size:,.1f} views per subscriber ({short(subscribers)} subscribers)")
    score = by_channel if by_channel is not None else by_size
    verdict = "strong outlier" if score >= 10 else "outlier" if score >= 5 else "weak outlier" if score >= 2 else "not an outlier"
    if views < 10_000 and score >= 2:
        verdict = "weak outlier"
        parts.append("few views in total, so chance plays a large part")
    return verdict, score, "; ".join(parts)


def search(root, queries, shorts, limit):
    """For each query the most viewed matches, and how crowded it is: (query, total, recent, median, top)."""
    def one(q):
        words = urllib.parse.quote_plus(q)
        try:
            if shorts:
                hits = shorts_on(f"https://www.youtube.com/results?search_query={words}&sp=EgIQCQ%253D%253D&hl=en")
            else:
                hits = [{"title": e.get("title"), "views": e.get("view_count") or 0, "age": ""}
                        for e in ydl(root, f"ytsearch20:{q}", extract_flat=True)["entries"]]
        except Exception as e:
            return q, None, 0, 0, str(e)[:150]
        new = sum(bool(re.match(r"\d+ (second|minute|hour|day)", h["age"])) for h in hits)
        return q, len(hits), new, statistics.median([h["views"] for h in hits]) if hits else 0, sorted(hits, key=lambda h: -h["views"])[:limit]
    with ThreadPoolExecutor(3) as pool:
        return list(pool.map(one, queries))


def previews(info, folder, limit=3):
    """YouTube's own small preview pictures, for a link without a video file. Returns the saved files."""
    best = max(info.get("previews") or [], key=lambda f: f.get("width") or 0, default=None)
    urls = [f["url"] for f in (best or {}).get("fragments") or []]
    if len(urls) > limit:
        urls = [urls[round(i * (len(urls) - 1) / (limit - 1))] for i in range(limit)]
    out = []
    for i, url in enumerate(urls + ([info["thumbnail"]] if info.get("thumbnail") else [])):
        f = folder / (f"preview_{i + 1}.jpg" if i < len(urls) else "thumbnail.jpg")
        try:
            data = page(url)
        except OSError:
            continue
        from io import BytesIO
        from PIL import Image
        Image.open(BytesIO(data)).convert("RGB").save(f, quality=85)
        out.append(f)
    return out
