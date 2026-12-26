"""Finds private details in pictures and text, and covers them with a solid bar.

Never blur or pixels: both can be undone. The covered letters are replaced in a new file.
"""
import re

KEY = (r"sk-[\w-]{12,}|sk_(?:live|test)_\w{10,}|rk_(?:live|test)_\w{10,}|pk_live_\w{10,}|gh[pousr]_\w{16,}|github_pat_\w{20,}"
       r"|glpat-[\w-]{12,}|A[KS]IA[0-9A-Z]{12,}|AIza[\w-]{20,}|xox[abeoprs]-[\w-]{10,}|hf_\w{16,}|dapi[0-9a-f]{16,}"
       r"|SG\.[\w-]{10,}\.[\w-]{10,}|whsec_\w{10,}|npm_\w{20,}|ya29\.[\w-]{20,}|eyJ[\w-]{8,}\.[\w-]{8,}(?:\.[\w-]*)?"
       r"|-----BEGIN [A-Z ]*PRIVATE KEY-----")
PATTERNS = [
    ("key", re.compile(KEY)),
    ("password", re.compile(r"(?i)(?:password|passwd|passcode|pwd|secret|api[_ -]?key|access[_ -]?key|auth[_ -]?token|token|otp|cvv)[\"']?\s*[:=]\s*[\"']?(?P<v>[^\s\"',;)]{4,})")),
    ("password", re.compile(r"://(?P<v>[^\s/:@]*:[^\s/@]{3,}@[^\s\"'<>]+)")),
    ("password", re.compile(r"(?i)\bbearer\s+(?P<v>[\w.~+/-]{12,}=*)")),
    ("email", re.compile(r"[\w.+-]+\s?@\s?[\w-]+(?:\s?\.\s?[A-Za-z][\w-]*)+")),
    ("user and machine", re.compile(r"(?<![\w.])[\w.-]+@[\w.-]+(?=(?::|\s)[^\n]{0,80}?[%$#❯➜](?:\s|$))")),        # the prompt of a terminal
    ("user name", re.compile(r"(?:/Users|/home|[A-Z]:\\Users)[/\\](?!(?:shared|public|app|user|users|username|runner|root|node|ubuntu|admin|ec2-user|vagrant|jovyan|you|me|name|yourname)\b)(?P<v>[^/\\\s\"'<>•]{2,})", re.I)),
    ("UPI ID", re.compile(r"(?<![\w.])[\w.-]{2,}@[a-z][a-z0-9]{1,}\b(?![.-])")),
    ("card number", re.compile(r"(?<![\d.])\d{4}[ -]?\d{4}[ -]?\d{4}[ -]?\d{4}(?![\d.])|(?<!\d)3[47]\d{2}[ -]?\d{6}[ -]?\d{5}(?!\d)")),
    ("phone number", re.compile(r"\(?\+\s?\d{1,3}\)?[ -]?(?:\(?\d{2,5}\)?[ -]?){2,4}\d{2,5}(?!\d)|(?<![\d.,-])[6-9]\d{4}[ -]?\d{5}(?![\d.])|\(\d{3}\)\s?\d{3}[ -]\d{4}|(?<![\d-])\d{3}-\d{3}-\d{4}(?![\d-])")),
    ("Aadhaar number", re.compile(r"(?<![\d.,-])[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}(?![ -]?\d)")),
    ("PAN", re.compile(r"(?<![A-Za-z0-9])[A-Z]{3}[ABCFGHJLPTK0O][A-Z]\s?[0-9OIl]{4}\s?[A-Z](?![A-Za-z0-9])|(?<![A-Za-z0-9])[A-Z]{5}[0-9]{4}[A-Z](?![A-Za-z0-9])")),
    ("ID number", re.compile(r"(?<![\d-])\d{3}-\d{2}-\d{4}(?![\d-])")),
    ("IBAN", re.compile(r"(?<![A-Z0-9])[A-Z]{2}\d{2}(?:\s?[A-Z0-9]{4}){3,7}(?:\s?[A-Z0-9]{1,3})?(?![A-Z0-9])")),
]
LONG = re.compile(r"[A-Za-z0-9_+/=-]{20,}")
NAMED = re.compile(r"(?i)(password|passcode|secret|api key|access key|token|one[- ]time code|otp|cvv|pin)\b")


def looks_random(text):
    """A long run with digits, small and capital letters mixed is a key, a file name is not."""
    if not (re.search(r"[a-z]", text) and re.search(r"[A-Z]", text) and len(re.findall(r"\d", text)) >= 3):
        return False
    kinds = ["d" if c.isdigit() else "u" if c.isupper() else "l" if c.islower() else "s" for c in text]
    changes = sum(a != b for a, b in zip(kinds, kinds[1:]))
    return changes / len(text) > .3


def scan_text(text):
    """[(kind, start, end)] for one line of text, longest finds first, none overlapping."""
    found = []
    for kind, pattern in PATTERNS:
        for m in pattern.finditer(text):
            a, b = m.span("v") if "v" in pattern.groupindex else m.span()
            if kind == "password" and re.fullmatch(r"(?i)(none|null|true|false|str|string|os\.\w.*|getenv.*|env.*|\*+|•+|\.{3,}|<.*|\$.*|\{.*|\w+\(.*|required|optional|self\.\w+|process\.env.*)", text[a:b]):
                continue
            found.append((kind, a, b))
    for m in LONG.finditer(text):
        if looks_random(m.group()):
            found.append(("key", *m.span()))
    found.sort(key=lambda f: f[1] - f[2])
    kept = []
    for f in found:
        if not any(f[1] < k[2] and k[1] < f[2] for k in kept):
            kept.append(f)
    return sorted(kept, key=lambda f: f[1])


def _rows(lines):
    """Pieces that stand side by side, joined, so that a number split in two is still found."""
    order = sorted(range(len(lines)), key=lambda i: (lines[i]["box"][1] + lines[i]["box"][3] / 2))
    rows = []
    for i in order:
        x, y, w, h = lines[i]["box"]
        for row in rows:
            _, ry, _, rh = lines[row[-1]]["box"]
            if abs((ry + rh / 2) - (y + h / 2)) < min(h, rh) * .45:
                row.append(i)
                break
        else:
            rows.append([i])
    for row in rows:
        row.sort(key=lambda i: lines[i]["box"][0])
        group = [row[0]]
        for a, b in zip(row, row[1:]):
            ax, _, aw, ah = lines[a]["box"]
            if lines[b]["box"][0] - ax - aw < ah * 1.2:
                group.append(b)
            else:
                yield group
                group = [b]
        yield group


def scan_lines(lines):
    """Private details in what the reader saw: [{kind, line, start, end, text}]."""
    found = {}

    def add(kind, i, a, b):
        for (j, c, d) in list(found):
            if j == i and a < d and c < b:
                a, b = min(a, c), max(b, d)
                del found[(j, c, d)]
        found[(i, a, b)] = kind

    for i, line in enumerate(lines):
        for kind, a, b in scan_text(line["text"]):
            add(kind, i, a, b)
    alone = {i for (i, _, _) in found}
    for group in _rows(lines):
        if len(group) < 2:
            continue
        for glue in (" ", ""):
            text, starts = "", []
            for i in group:
                starts.append(len(text))
                text += lines[i]["text"] + glue
            for kind, a, b in scan_text(text):
                if kind not in ("phone number", "card number", "Aadhaar number", "IBAN", "email", "PAN"):
                    continue
                if kind == "email" and any(i in alone for i in group):
                    continue
                for i, s in zip(group, starts):
                    c, d = max(a, s) - s, min(b, s + len(lines[i]["text"])) - s
                    if c < d and lines[i]["text"][c:d].strip():
                        add(kind, i, c, d)
    # A long key that runs on in the next line, and a value under or beside a label such as "Password".
    for (i, a, b), kind in list(found.items()):
        if kind == "key" and not lines[i]["text"][b:].strip(" \"')"):
            x, y, w, h = lines[i]["box"]
            for j, other in enumerate(lines):
                ox, oy, ow, oh = other["box"]
                if 0 < oy - y < h * 2 and ox < x + w and abs(oh - h) < h * .5 and \
                        re.fullmatch(r"[\w+/=.-]{6,}[\"')]*", other["text"]) and re.search(r"\d", other["text"]) and re.search(r"[A-Za-z]", other["text"]) \
                        and not re.search(r"\.\w{2,4}$", other["text"]):
                    add("key", j, 0, len(other["text"]))
    for i, line in enumerate(lines):
        if not NAMED.search(line["text"]) or len(line["text"]) > 28:
            continue
        x, y, w, h = line["box"]
        for j, other in enumerate(lines):
            ox, oy, ow, oh = other["box"]
            text = other["text"].strip()
            beside = abs((oy + oh / 2) - (y + h / 2)) < h * .6 and 0 < ox - x - w < h * 14
            under = 0 < oy - y < h * 2.6 and abs(ox - x) < h * 1.5
            if (beside or under) and re.fullmatch(r"\S{4,}", text) and re.search(r"\d", text) and \
                    not re.fullmatch(r"[\d.,:/%-]+|\S+\.\w{2,4}", text) or \
                    ((beside or under) and re.fullmatch(r"\d{4,8}", text) and re.search(r"(?i)code|otp|pin|cvv|passcode", line["text"])):
                add("password", j, 0, len(other["text"]))
    return [{"kind": k, "line": i, "start": a, "end": b, "text": lines[i]["text"][a:b]}
            for (i, a, b), k in sorted(found.items())]


def hint(text):
    """Enough to recognise a find, never the whole of it."""
    text = text.strip()
    return text[:3] + "…" + f" ({len(text)} letters)"


def _join(boxes):
    """Boxes that overlap a lot become one."""
    out = []
    for kind, b in boxes:
        for k in out:
            c = k[1]
            ix = min(b[0] + b[2], c[0] + c[2]) - max(b[0], c[0])
            iy = min(b[1] + b[3], c[1] + c[3]) - max(b[1], c[1])
            if ix > 0 and iy > min(b[3], c[3]) * .5:
                x, y = min(b[0], c[0]), min(b[1], c[1])
                k[1] = [x, y, max(b[0] + b[2], c[0] + c[2]) - x, max(b[1] + b[3], c[1] + c[3]) - y]
                break
        else:
            out.append([kind, list(b)])
    return out


def to_gaps(im, box, letter):
    """The box made wider until both ends stand in a gap between two letters. The reader is wrong by up to a letter,
    and the edge of a letter that still shows gives the word away; a neighbour that is covered too does no harm."""
    import numpy as np
    x, y, w, h = box
    y0, y1 = max(0, int(y)), min(im.height, int(y + h) + 1)
    x0, x1 = max(0, int(x - letter * .45)), min(im.width, int(x + w + letter * .45) + 1)
    far0, far1 = max(0, int(x0 - letter * 1.6)), min(im.width, int(x1 + letter * 1.6) + 1)
    part = np.asarray(im.crop((far0, y0, far1, y1))).astype(int)
    if part.size == 0:
        return [x0, y, x1 - x0, h]
    colours, counts = np.unique(part.reshape(-1, 3) // 8, axis=0, return_counts=True)
    ink = np.abs(part - (colours[counts.argmax()] * 8 + 4)).max(axis=2) > 24
    ink[ink.mean(axis=1) > .9, :] = False       # a line under or over the words has no gaps
    full = ink.any(axis=0)
    left, right = x0 - far0, x1 - far0 - 1
    while left > 0 and full[left]:
        left -= 1
    while right < len(full) - 1 and full[right]:
        right += 1
    return [far0 + left, y, right - left + 1, h]


def whole_name(text, a, b):
    """rahul in rahul.menon or rahul-m: what hangs on it with a dot, a line or a digit belongs to the name."""
    first = re.search(r"(?:\w+[._-])*\w*$", text[:a])
    last = re.match(r"\w*(?:[._-]\w+)*", text[b:])
    return first.start(), b + last.end()


def word_boxes(im, lines, words):
    """Every place of words the user named, with what belongs to it: [[kind, box, hint]]."""
    from read import find, span_box
    out = []
    for hit in find(lines, words):
        n, a, b = hit["at"]
        a, b = whole_name(lines[n]["text"], a, b)
        box = span_box(lines[n], a, b)
        out.append(["your words", to_gaps(im, box, box[2] / max(1, b - a)), hint(lines[n]["text"][a:b])])
    return out


def private_boxes(path, keep=()):
    """Reads the picture twice, normal and enlarged, and returns [kind, box, hint] for all finds."""
    from read import open_rgb, plain, read, span_box
    kept = {plain(k) for k in keep}
    im, boxes, hints = open_rgb(path), [], {}
    for zoom in (1, 2):
        lines = read(path, zoom)
        for f in scan_lines(lines):
            if plain(f["text"]) in kept:
                continue
            box = span_box(lines[f["line"]], f["start"], f["end"])
            box = to_gaps(im, box, box[2] / max(1, f["end"] - f["start"]))
            boxes.append((f["kind"], box))
            hints[tuple(round(v) for v in box)] = hint(f["text"])
    out = []
    for kind, b in _join(boxes):
        near = min(hints, key=lambda k: abs(k[0] - b[0]) + abs(k[1] - b[1])) if hints else None
        out.append([kind, b, hints.get(near, "")])
    return out


def bar_colour(im, box):
    """A quiet bar that is clearly there: between the ground and the letters under it."""
    import numpy as np
    x, y, w, h = (int(v) for v in box)
    part = np.asarray(im.crop((x, y, x + max(1, w), y + max(1, h)))).reshape(-1, 3)
    colours, counts = np.unique(part // 8, axis=0, return_counts=True)
    ground = colours[counts.argmax()] * 8 + 4
    light = ground @ [.299, .587, .114] > 128
    mix = np.array([0, 0, 0]) if light else np.array([255, 255, 255])
    return tuple(int(v) for v in ground * .74 + mix * .26)


def cover(im, boxes, colour=None):
    """A copy of the picture in which each box is one flat colour."""
    from PIL import ImageDraw
    out = im.copy()
    draw = ImageDraw.Draw(out)
    done = []
    for box in boxes:
        x, y, w, h = box
        x0, y0 = max(0, int(x)), max(0, int(y))
        x1, y1 = min(im.width - 1, int(x + w + 1)), min(im.height - 1, int(y + h + 1))
        draw.rectangle((x0, y0, x1, y1), fill=colour or bar_colour(im, box))
        done.append([x0, y0, x1 - x0 + 1, y1 - y0 + 1])
    return out, done


def dots(count):
    """As long as the words, but a long one gets short: it shall not make its line endless."""
    return "•" * (count if count <= 24 else 12)


def hide_text(text, keep=()):
    """The same text with each private detail turned into dots."""
    lines, found = text.split("\n"), []
    for n, line in enumerate(lines):
        for kind, a, b in scan_text(line):
            if line[a:b] in keep:
                continue
            found.append((n + 1, kind, hint(line[a:b])))
            lines[n] = lines[n][:a] + dots(b - a) + lines[n][b:]
    return "\n".join(lines), found
