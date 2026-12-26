"""Reads a TrueType font: which letters it has, their outlines and the space between pairs. Standard library only.
Shapes come from the default style of a variable font. Scripts that join or reorder letters need a browser."""
import struct
from pathlib import Path


class Font:
    def __init__(self, path):
        self.data = d = Path(path).read_bytes()
        if d[:4] == b"wOF2":
            raise ValueError("woff2 is packed; give the .ttf file of this font")
        if d[:4] == b"OTTO":
            raise ValueError("this .otf keeps its letters in another way; give the .ttf file of this font")
        if d[:4] not in (b"\0\1\0\0", b"true"):
            raise ValueError("this is not a TrueType font (.ttf)")
        self.tables = {d[12 + 16 * i:16 + 16 * i].decode("latin1"): struct.unpack(">II", d[20 + 16 * i:28 + 16 * i]) for i in range(self.u16(4))}
        head, hhea = self.at("head"), self.at("hhea")
        self.upm, self.long = self.u16(head + 18), self.u16(head + 50)
        self.ascent, self.descent, self.wide = self.i16(hhea + 4), self.i16(hhea + 6), self.u16(hhea + 34)
        os2 = self.at("OS/2") if "OS/2" in self.tables else None
        new = os2 is not None and self.u16(os2) >= 2
        self.x_height, self.cap = (self.i16(os2 + 86), self.i16(os2 + 88)) if new else (0, 0)
        self.cap = self.cap or round(.7 * self.upm)
        self.cmap = self._cmap()
        self._pairs = self._kern()

    def at(self, name):
        return self.tables[name][0]

    def u16(self, p):
        return struct.unpack_from(">H", self.data, p)[0]

    def i16(self, p):
        return struct.unpack_from(">h", self.data, p)[0]

    def u32(self, p):
        return struct.unpack_from(">I", self.data, p)[0]

    @property
    def family(self):
        p = self.at("name")
        store, found = p + self.u16(p + 4), {}
        for i in range(self.u16(p + 2)):
            r = p + 6 + 12 * i
            plat, _, _, num, size, off = struct.unpack_from(">6H", self.data, r)
            if num in (1, 16):
                found[num] = self.data[store + off:store + off + size].decode("latin1" if plat == 1 else "utf-16-be", "replace")
        return found.get(16) or found.get(1) or "Unnamed"

    def _cmap(self):
        p, out = self.at("cmap"), {}
        for i in range(self.u16(p + 2)):
            t = p + self.u32(p + 8 + 8 * i)
            kind = self.u16(t)
            if kind == 4:
                n = self.u16(t + 6) // 2
                for s in range(n):
                    end, start = self.u16(t + 14 + 2 * s), self.u16(t + 16 + 2 * n + 2 * s)
                    delta, ro = self.u16(t + 16 + 4 * n + 2 * s), t + 16 + 6 * n + 2 * s
                    off = self.u16(ro)
                    for c in range(start, min(end, 0xFFFE) + 1):
                        g = (c + delta) & 0xFFFF if not off else self.u16(ro + off + 2 * (c - start))
                        g = (g + delta) & 0xFFFF if off and g else g
                        if g:
                            out.setdefault(c, g)
            elif kind == 12:
                for g in range(self.u32(t + 12)):
                    a, b, s = struct.unpack_from(">III", self.data, t + 16 + 12 * g)
                    for c in range(a, b + 1):
                        out.setdefault(c, s + c - a)
        return out

    def advance(self, g):
        return self.u16(self.at("hmtx") + 4 * min(g, self.wide - 1))

    def contours(self, g, depth=0):
        """[[(x, y, on_curve)...]...] in font units, y up."""
        loca, glyf = self.at("loca"), self.at("glyf")
        a, b = ((self.u32(loca + 4 * g), self.u32(loca + 4 * g + 4)) if self.long else (2 * self.u16(loca + 2 * g), 2 * self.u16(loca + 2 * g + 2)))
        if a == b or depth > 5:
            return []
        p = glyf + a
        n = self.i16(p)
        p += 10
        if n < 0:
            out = []
            while True:
                flags, part = self.u16(p), self.u16(p + 2)
                p += 4
                if flags & 1:
                    dx, dy = self.i16(p), self.i16(p + 2)
                    p += 4
                else:
                    dx, dy = struct.unpack_from(">bb", self.data, p)
                    p += 2
                if not flags & 2:
                    dx = dy = 0
                m, f = [1, 0, 0, 1], lambda q: self.i16(q) / 16384
                if flags & 8:
                    m = [f(p), 0, 0, f(p)]; p += 2
                elif flags & 64:
                    m = [f(p), 0, 0, f(p + 2)]; p += 4
                elif flags & 128:
                    m = [f(p), f(p + 2), f(p + 4), f(p + 6)]; p += 8
                out += [[(m[0] * x + m[2] * y + dx, m[1] * x + m[3] * y + dy, o) for x, y, o in c] for c in self.contours(part, depth + 1)]
                if not flags & 32:
                    return out
        ends = [self.u16(p + 2 * i) for i in range(n)]
        p += 2 * n
        p += 2 + self.u16(p)
        flags = []
        while len(flags) <= ends[-1]:
            f = self.data[p]; p += 1
            flags.append(f)
            if f & 8:
                flags += [f] * self.data[p]; p += 1
        axes = []
        for short, same in ((2, 16), (4, 32)):
            v, row = 0, []
            for f in flags:
                if f & short:
                    v += self.data[p] if f & same else -self.data[p]; p += 1
                elif not f & same:
                    v += self.i16(p); p += 2
                row.append(v)
            axes.append(row)
        pts, out, s = [(x, y, bool(f & 1)) for x, y, f in zip(*axes, flags)], [], 0
        for e in ends:
            out.append(pts[s:e + 1])
            s = e + 1
        return out

    # ---- space between pairs (GPOS pair adjustment) ----
    def _cover(self, p):
        if self.u16(p) == 1:
            return {self.u16(p + 4 + 2 * i): i for i in range(self.u16(p + 2))}
        out = {}
        for i in range(self.u16(p + 2)):
            a, b, s = struct.unpack_from(">HHH", self.data, p + 4 + 6 * i)
            out.update({g: s + g - a for g in range(a, b + 1)})
        return out

    def _classes(self, p):
        if self.u16(p) == 1:
            return {self.u16(p + 2) + i: self.u16(p + 6 + 2 * i) for i in range(self.u16(p + 4))}
        out = {}
        for i in range(self.u16(p + 2)):
            a, b, c = struct.unpack_from(">HHH", self.data, p + 4 + 6 * i)
            out.update({g: c for g in range(a, b + 1)})
        return out

    def _kern(self):
        if "GPOS" not in self.tables:
            return []
        g = self.at("GPOS")
        feats, looks, wanted, out = g + self.u16(g + 6), g + self.u16(g + 8), set(), []
        for i in range(self.u16(feats)):
            if self.data[feats + 2 + 6 * i:feats + 6 + 6 * i] == b"kern":
                f = feats + self.u16(feats + 6 + 6 * i)
                wanted |= {self.u16(f + 4 + 2 * k) for k in range(self.u16(f + 2))}
        for i in sorted(wanted):
            l = looks + self.u16(looks + 2 + 2 * i)
            subs = []
            for k in range(self.u16(l + 4)):
                s, kind = l + self.u16(l + 6 + 2 * k), self.u16(l)
                if kind == 9:
                    kind, s = self.u16(s + 2), s + self.u32(s + 4)
                if kind == 2:
                    subs.append(s)
            out.append([(s, self._cover(s + self.u16(s + 2))) for s in subs])
        return out

    def kern(self, a, b):
        size = lambda fmt: 2 * bin(fmt).count("1")
        total = 0
        for look in self._pairs:
            for s, cover in look:
                if a not in cover:
                    continue
                f1, f2 = self.u16(s + 4), self.u16(s + 6)
                n = size(f1) + size(f2)
                skip = 2 * bin(f1 & 3).count("1")
                if self.u16(s) == 1:
                    p = s + self.u16(s + 10 + 2 * cover[a])
                    rec = next((p + 2 + i * (2 + n) for i in range(self.u16(p)) if self.u16(p + 2 + i * (2 + n)) == b), None)
                    if rec is None:
                        continue
                    total += self.i16(rec + 2 + skip) if f1 & 4 else 0
                    break
                c1, c2 = self._classes(s + self.u16(s + 8)).get(a, 0), self._classes(s + self.u16(s + 10)).get(b, 0)
                total += self.i16(s + 16 + (c1 * self.u16(s + 14) + c2) * n + skip) if f1 & 4 else 0
                break
        return total

    def missing(self, text):
        return [c for c in dict.fromkeys(text) if ord(c) not in self.cmap and not c.isspace()]

    def path(self, text, size=100, spacing=0.0):
        """One line of text as one shape: (svg path data, width)."""
        parts, width = self.letters(text, size, spacing)
        return "".join(d for _, d in parts), width

    def letters(self, text, size=100, spacing=0.0):
        """([(letter, svg path data)...], width). The baseline is y=0; spacing is in em."""
        k, x, last, all_ = size / self.upm, 0, None, []
        n = lambda v: f"{v:.2f}".rstrip("0").rstrip(".") if "." in f"{v:.2f}" else str(v)
        for ch in text:
            g = self.cmap.get(ord(ch), 0)
            if last is not None:
                x += self.kern(last, g) + spacing * self.upm
            out = []
            for c in self.contours(g):
                P = [((x + px) * k, -py * k, o) for px, py, o in c]
                if len(P) < 2:
                    continue
                start = next((i for i, q in enumerate(P) if q[2]), None)
                if start is None:
                    P.insert(0, ((P[0][0] + P[-1][0]) / 2, (P[0][1] + P[-1][1]) / 2, True)); start = 0
                P = P[start:] + P[:start] + [P[start]]
                s, ctrl = [f"M{n(P[0][0])} {n(P[0][1])}"], None
                for px, py, o in P[1:]:
                    if o:
                        s.append(f"Q{n(ctrl[0])} {n(ctrl[1])} {n(px)} {n(py)}" if ctrl else f"L{n(px)} {n(py)}")
                        ctrl = None
                    else:
                        if ctrl:
                            mx, my = (ctrl[0] + px) / 2, (ctrl[1] + py) / 2
                            s.append(f"Q{n(ctrl[0])} {n(ctrl[1])} {n(mx)} {n(my)}")
                        ctrl = (px, py)
                if ctrl:
                    s.append(f"Q{n(ctrl[0])} {n(ctrl[1])} {n(P[-1][0])} {n(P[-1][1])}")
                out.append("".join(s) + "Z")
            if out:
                all_.append((ch, "".join(out)))
            x += self.advance(g)
            last = g
        return all_, x * k
