"""Search Openverse for CC0 and CC BY sounds and pictures, download one, and keep its credit."""
import json
import re
import urllib.error
import urllib.parse
import urllib.request

from repo_env import die

API = "https://api.openverse.org/v1/"
AGENT = {"User-Agent": "storyboard-skill/1.0"}
TYPES = {"audio": {"mp3": "audio/mpeg", "wav": "audio/wav", "ogg": "audio/ogg", "flac": "audio/flac"},
         "images": {"jpg": "image/jpeg", "png": "image/png", "svg": "image/svg+xml", "webp": "image/webp", "gif": "image/gif"}}


def get(url, limit=60_000_000):
    if not url.startswith("https://"):
        die(f"refusing a link that is not https: {url}")
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=40) as r:
            data = r.read(limit + 1)
    except urllib.error.HTTPError as e:
        die("Openverse allows 20 searches a minute and 200 a day; wait and try again" if e.code == 429 else f"{url}: {e}")
    except OSError as e:
        die(f"{url}: {e}")
    if len(data) > limit:
        die("the file is larger than 60 MB")
    return data


def find(query, kind, limit=8):
    q = urllib.parse.urlencode({"q": query, "license": "cc0,by", "page_size": 20})
    rows = [r for r in json.loads(get(f"{API}{kind}/?{q}"))["results"] if r["license"] in ("cc0", "by")]
    if kind == "audio":  # effects are short; long recordings need cutting
        rows.sort(key=lambda r: (r.get("duration") or 1e9) > 15000)
    for r in rows[:limit]:
        size = f"{(r.get('duration') or 0) / 1000:.1f}s" if kind == "audio" else f"{r.get('width')}x{r.get('height')}"
        print(f"{r['id']}  {r['license'].upper():<4} {size:>10}  {(r.get('title') or '')[:60]}  {r['foreign_landing_url']}")
    if not rows:
        print("nothing found; use plainer words, or put it on the user's list")


def looks_like(data, ext):
    head = data[:16]
    return {"mp3": head[:3] == b"ID3" or head[:1] == b"\xff", "wav": head[:4] == b"RIFF", "ogg": head[:4] == b"OggS",
            "flac": head[:4] == b"fLaC", "jpg": head[:3] == b"\xff\xd8\xff", "png": head[:4] == b"\x89PNG",
            "webp": head[8:12] == b"WEBP", "gif": head[:3] == b"GIF", "svg": b"<svg" in data[:3000].lower()}.get(ext, False)


def fetch(ident, kind, target):
    if not re.fullmatch(r"[0-9a-f-]{36}", ident):
        die("use the id printed by find")
    ext = target.suffix.lower().lstrip(".").replace("jpeg", "jpg")
    if ext not in TYPES[kind]:
        die(f"name the file with one of: {', '.join(TYPES[kind])}")
    r = json.loads(get(f"{API}{kind}/{ident}/"))
    if r["license"] not in ("cc0", "by"):
        die(f"licence is {r['license']}; only CC0 and CC BY are used")
    data = get(r["url"])
    real = next((e for e in TYPES[kind] if looks_like(data, e)), None)
    if real != ext:
        die(f"this file is {real or 'not a known media type'}, so name it {target.stem}.{real}" if real else "not a usable media file")
    if ext == "svg" and re.search(rb"<script|\son\w+\s*=|javascript:", data, re.I):
        die("this SVG contains scripts; choose another")
    if target.exists():
        die(f"{target} already exists; choose another name")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    credits = target.parent / "credits.json"
    known = json.loads(credits.read_text(encoding="utf-8")) if credits.is_file() else {}
    known[target.name] = {"title": r.get("title"), "creator": r.get("creator"), "license": r["license"],
                          "license_url": r.get("license_url"), "page": r["foreign_landing_url"],
                          "credit": r.get("attribution") if r["license"] == "by" else None}
    credits.write_text(json.dumps(known, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"saved {target} ({r['license'].upper()}, {r['foreign_landing_url']})")
