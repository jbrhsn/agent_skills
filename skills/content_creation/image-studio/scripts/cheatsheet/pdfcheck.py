"""Reads back a PDF that Chrome wrote: page count, page sizes and the words a reader can select.
Standard library only. Made for Chrome's own PDFs, not for every PDF in the world."""
import re, sys, zlib


def objects(d):
    return {int(m[1]): m[2] for m in re.finditer(rb"(?:^|\n)(\d+) 0 obj\n(.*?)\nendobj", d, re.S)}


def stream(o):
    m = re.search(rb"stream\r?\n(.*?)\r?\nendstream", o, re.S)
    if not m:
        return b""
    try:
        return zlib.decompress(m[1]) if b"/FlateDecode" in o[:m.start()] else m[1]
    except zlib.error:
        return b""


def cmap(data):
    out, u = {}, lambda h: bytes.fromhex(h.decode()).decode("utf-16-be", "replace")
    for block in re.findall(rb"beginbfchar(.*?)endbfchar", data, re.S):
        for a, b in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block):
            out[int(a, 16)] = u(b)
    for block in re.findall(rb"beginbfrange(.*?)endbfrange", data, re.S):
        for a, b, c in re.findall(rb"<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>\s*<([0-9A-Fa-f]+)>", block):
            for i in range(int(a, 16), int(b, 16) + 1):
                s = u(c)
                out[i] = s[:-1] + chr(ord(s[-1]) + i - int(a, 16))
    return out


STR = rb"<([0-9A-Fa-f\s]*)>|\(((?:\\.|[^\\()])*)\)"


def read(data):
    """[(width, height, text)] for each page, in points."""
    obs, fonts, pages = objects(data), {}, []

    def font(n):
        if n not in fonts:
            o = obs.get(n, b"")
            t = re.search(rb"/ToUnicode (\d+) 0 R", o)
            fonts[n] = (cmap(stream(obs.get(int(t[1]), b""))) if t else {}, 2 if b"/Type0" in o else 1)
        return fonts[n]

    def words(content, res, deep=0):
        names, now, out = {}, ({}, 2), []
        block = re.search(rb"/Font <<(.*?)>>", res, re.S)
        if block:
            names = {a: int(b) for a, b in re.findall(rb"/(\w+) (\d+) 0 R", block[1])}
        forms = dict(re.findall(rb"/(X\w+) (\d+) 0 R", res))
        for m in re.finditer(rb"/(\w+) [\d.-]+ Tf|/(\w+) Do\b|((?:<[0-9A-Fa-f\s]*>|\((?:\\.|[^\\()])*\)|\[(?:\((?:\\.|[^\\()])*\)|[^\]()])*\])) ?T[jJ]|\bET\b", content):
            if m[1]:
                now = font(names[m[1]]) if m[1] in names else ({}, 2)
            elif m[2]:
                if m[2] in forms and deep < 6:
                    o = obs.get(int(forms[m[2]]), b"")
                    out.append(words(stream(o), o.split(b"stream", 1)[0], deep + 1))
            elif m[3]:
                table, size = now
                for h, s in re.findall(STR, m[3]):
                    raw = bytes.fromhex(re.sub(rb"\s", b"", h).decode()) if h else \
                        re.sub(rb"\\([0-7]{1,3}|.)", lambda k: bytes([int(k[1], 8)]) if k[1].isdigit() else {b"n": b"\n", b"r": b"\r", b"t": b"\t", b"b": b"\b", b"f": b"\f"}.get(k[1], k[1]), s, flags=re.S)
                    out += [table.get(int.from_bytes(raw[i:i + size], "big"), "") for i in range(0, len(raw), size)]
            else:
                out.append(" ")
        return "".join(out)

    for o in obs.values():
        if not re.match(rb"<<\s*/Type\s*/Page\b(?!s)", o):
            continue
        box = re.search(rb"/MediaBox\s*\[\s*([\d.-]+) ([\d.-]+) ([\d.-]+) ([\d.-]+)", o)
        body = re.search(rb"/Contents (\d+) 0 R", o)
        w, h = (float(box[3]) - float(box[1]), float(box[4]) - float(box[2])) if box else (0, 0)
        pages.append((w, h, words(stream(obs.get(int(body[1]), b"")), o) if body else ""))
    return pages


if __name__ == "__main__":
    for i, (w, h, t) in enumerate(read(open(sys.argv[1], "rb").read()), 1):
        print(f"--- page {i}: {w:g} x {h:g} pt, {len(t.split())} words\n{t}")
