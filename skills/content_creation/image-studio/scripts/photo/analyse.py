"""Measure a photo, say in words what the numbers mean, propose careful first fixes, and check an edit for damage."""
import cv2
import numpy as np

import masks as mk
from core import blur, finish_range, luma, perceptual, resize_long, smooth, to_oklab
from ops import cast

WHEEL = [(0, "pink"), (27, "red"), (58, "orange"), (100, "yellow"), (142, "green"), (195, "teal"), (255, "blue"), (305, "purple"), (345, "magenta"), (360, "pink")]


def hue_name(h):
    return min(WHEEL, key=lambda w: abs(w[0] - h % 360))[1]


def tilt(img):
    """The angle that would straighten the photo, and how sure that is, from long lines close to level or upright."""
    g = (perceptual(luma(np.clip(resize_long(img, 1000), 0, 1))) * 255).astype(np.uint8)
    lines = cv2.HoughLinesP(cv2.Canny(cv2.GaussianBlur(g, (0, 0), 1.4), 50, 130), 1, np.pi / 720, 70, minLineLength=max(g.shape) * 0.12, maxLineGap=8)
    if lines is None:
        return 0.0, 0.0
    x0, y0, x1, y1 = lines.reshape(-1, 4).T.astype(np.float64)
    a, n = np.degrees(np.arctan2(y1 - y0, x1 - x0)), np.hypot(x1 - x0, y1 - y0)
    level = (a + 45) % 90 - 45
    flat = np.abs((a + 90) % 180 - 90) < 9
    use = np.abs(level) < 9
    if flat.sum() >= 2:  # level lines say more than upright ones, which also lean with perspective
        use &= flat
    if use.sum() < 2:
        return 0.0, 0.0
    level, n = level[use], n[use]
    order = np.argsort(level)
    mid = float(level[order][np.searchsorted(np.cumsum(n[order]), n.sum() / 2)])
    agree = float(n[np.abs(level - mid) < 0.7].sum() / n.sum()) * min(1.0, n.sum() / (1.2 * max(g.shape)))
    return -mid, agree


def noise(img):
    """Grain in the flattest parts, on the perceptual scale."""
    h, w = img.shape[:2]
    v = perceptual(luma(img[h // 4:h * 3 // 4, w // 4:w * 3 // 4]))
    fine = v - cv2.GaussianBlur(v, (0, 0), 1.2)
    b = 24
    hh, ww = fine.shape[0] // b * b, fine.shape[1] // b * b
    if not hh or not ww:
        return 0.0
    tiles = fine[:hh, :ww].reshape(hh // b, b, ww // b, b).swapaxes(1, 2).reshape(-1, b * b)
    mean = v[:hh, :ww].reshape(hh // b, b, ww // b, b).swapaxes(1, 2).reshape(-1, b * b).mean(axis=1)
    ok = (mean > 0.08) & (mean < 0.92)
    return float(np.percentile(tiles[ok].std(axis=1), 15)) if ok.sum() > 5 else 0.0


def measure(photo, img=None):
    img = photo.img if img is None else img
    seen = finish_range(np.maximum(img, 0))
    v = perceptual(luma(seen))[::2, ::2]
    lab = to_oklab(seen[::2, ::2])
    C = np.hypot(lab[..., 1], lab[..., 2])
    m = {"p": dict(zip((1, 5, 50, 95, 99), np.percentile(v, (1, 5, 50, 95, 99)).round(3).tolist())),
         "white": float((seen.min(axis=2) > 0.985).mean() * 100), "burnt": float((seen.max(axis=2) > 0.995).mean() * 100), "black": float((v < 0.035).mean() * 100),
         "over": float((perceptual(luma(img)) > 1.0).mean() * 100), "chroma": float(C.mean()), "grey": bool(np.percentile(C, 98) < 0.012)}
    small = resize_long(seen, 500)
    m["haze"] = float(np.percentile(cv2.erode(perceptual(small.min(axis=2)), np.ones((9, 9), np.uint8)), 20))
    c = to_oklab(cast(img)[None])[0]
    m["cast"], m["cast_hue"] = float(np.hypot(c[1], c[2])), float(np.degrees(np.arctan2(c[2], c[1])) % 360)
    if photo.faces:
        h, w = photo.shape
        full = perceptual(luma(seen))
        y = [float(np.median(full[mk.face_mask(photo, i) > 0.6])) if (mk.face_mask(photo, i) > 0.6).any() else 0 for i in range(min(3, len(photo.faces)))]
        ring = (mk.face_mask(photo, 0, 3.2) > 0.4) & (mk.face_mask(photo, 0, 1.5) < 0.05)
        m["face"], m["around"] = y[0], float(np.median(full[ring])) if ring.any() else m["p"][50]
        skin = photo.mask("skin") > 0.6
        if skin.sum() > 200:
            s = to_oklab(seen)[skin]
            m["skin_hue"], m["skin_chroma"] = float(np.degrees(np.arctan2(np.median(s[:, 2]), np.median(s[:, 1])))), float(np.hypot(np.median(s[:, 1]), np.median(s[:, 2])))
            v2 = full
            size = photo.faces[0]["size"] * max(h, w)
            fine = v2 - cv2.GaussianBlur(v2, (0, 0), max(0.8, size * 0.012))
            m["pores"] = float(np.std(fine[skin]) / max(np.median(v2[skin]), 0.05))
    return m


def describe(photo, m, grain):
    p, out = m["p"], []
    key = "dark" if p[50] < 0.22 else "a little dark" if p[50] < 0.34 else "bright" if p[50] > 0.66 else "balanced"
    out.append(f"LIGHT   {key}: middle {p[50]:.2f}, darkest {p[1]:.2f}, brightest {p[99]:.2f} (0 black, 0.46 middle grey, 1 white)")
    ends = []
    if m["burnt"] > 0.3:
        ends.append(f"{m['burnt']:.1f} % burnt out" + (", partly in one colour only" if m["burnt"] > 2 * m["white"] + 0.3 else ""))
    if m["black"] > 3:
        ends.append(f"{m['black']:.0f} % pure black")
    if photo.info["raw"] and m["over"] > 0.3:
        ends.append(f"{m['over']:.1f} % lies above white and can come back with tone highlights below 0")
    if ends:
        out.append("ENDS    " + "; ".join(ends))
    if m["grey"]:
        out.append("COLOUR  the photo is black and white already")
    else:
        strength = "none to speak of" if m["cast"] < 0.012 else f"{'slight' if m['cast'] < 0.03 else 'clear' if m['cast'] < 0.06 else 'strong'} {hue_name(m['cast_hue'])}"
        rich = "pale" if m["chroma"] < 0.03 else "rich" if m["chroma"] > 0.09 else "normal"
        out.append(f"COLOUR  {rich}; cast in the grey parts: {strength}" + (" (may be the mood of the light, so look before you remove it)" if m["cast"] >= 0.03 and 40 < m["cast_hue"] < 110 else ""))
    if m["haze"] > 0.33:
        out.append(f"HAZE    likely, nothing in the photo is really dark (veil {m['haze']:.2f})")
    iso = photo.info.get("iso")
    if grain > 0.012 or (iso or 0) >= 1600:
        out.append(f"GRAIN   {'strong' if grain > 0.025 else 'visible'} ({grain:.3f}" + (f", ISO {iso})" if iso else ")"))
    for i, f in enumerate(photo.faces[:4]):
        c, b = f["center"], f["box"]
        text = f"FACE {i}  centre {c[0]:.2f},{c[1]:.2f}, {b[3] * 100:.0f} % of the height" + (", from the side" if f["profile"] else "")
        if i == 0:
            text += f", brightness {m['face']:.2f}, around it {m['around']:.2f}" + (". Much darker than its surroundings: a backlit person, or deep skin that is meant to be this rich. Your eyes decide" if dark_face(m) else "")
        out.append(text)
    if len(photo.faces) > 4:
        out.append(f"        and {len(photo.faces) - 4} more faces")
    return out


def dark_face(m):
    return "face" in m and m["face"] < 0.4 and m["around"] > m["face"] * 1.7 and m["around"] > 0.45


def first_fixes(photo, m, grain):
    """Small, safe corrections. Taste belongs to the style part, and to whoever edits."""
    p, fix, geometry = m["p"], [], {}
    angle, sure = tilt(photo.source)
    if sure > 0.55 and 0.35 < abs(angle) < 6 and not (photo.faces and photo.faces[0]["size"] > 0.25):
        geometry["rotate"] = round(angle, 1)
    if grain > 0.014 or (photo.info.get("iso") or 0) >= 1600:
        fix.append({"op": "denoise", "luma": int(min(45, 12 + grain * 900)), "chroma": 60, "why": "grain"})
    if not m["grey"] and m["cast"] > 0.014:
        warm = 35 < m["cast_hue"] < 115
        k = 25 if warm else 55 if m["cast"] < 0.08 else 35
        fix.append({"op": "white_balance", "auto": k, "why": f"{hue_name(m['cast_hue'])} cast" + (", mostly kept, since warm light is often the mood" if warm else "")})
    tone = {}
    lowkey = p[50] < 0.2 and p[95] > 0.4 and m["black"] > 25
    if not lowkey and not 0.42 < m.get("face", 0) < 0.75:  # a well-lit face means the light is a choice
        ev = float(np.clip(0.55 * 2.2 * np.log2((0.42 if p[50] < 0.36 else 0.58) / max(p[50], 0.03)), -0.8, 1.1)) if not 0.36 <= p[50] <= 0.66 else 0
        if ev > 0 and p[95] > 0.88:  # already bright at the top, so open the dark parts instead
            tone["shadows"] = int(min(32, ev * 32))
            ev *= 0.25
        if abs(ev) >= 0.12:
            fix.append({"op": "exposure", "ev": round(ev, 2), "why": "the photo is too " + ("dark" if ev > 0 else "bright")})
    top = m["over"] + m["burnt"]
    if top > 0.4:
        tone["highlights"] = -int(min(40, 14 + top * 3))
    if p[1] > 0.09 and m["haze"] < 0.45:
        tone["blacks"] = -int(min(60, (p[1] - 0.05) * 300))
    if p[99] < 0.86 and not lowkey:
        tone["whites"] = int(min(45, (0.95 - p[99]) * 200))
    if tone:
        fix.append({"op": "tone", **tone, "why": "ends of the brightness range"})
    if m["haze"] > 0.36 and not (photo.faces and photo.faces[0]["size"] > 0.12):
        fix.append({"op": "dehaze", "value": int(min(45, (m["haze"] - 0.25) * 130)), "why": "veil of haze"})
    if dark_face(m):
        fix.append({"op": "exposure", "ev": round(float(np.clip(np.log2(m["around"] / m["face"]) * 0.7, 0.3, 1.0)), 2), "mask": "subject", "off": True, "why": "only if the person stands against the light; remove off to use it"})
    return geometry, fix, (angle, sure)


def check(photo, before, after, seen_img):
    """Compare the finished edit with the start and name what went wrong, with the way out."""
    out = []
    if after["burnt"] > before["burnt"] + 1.0:
        out.append(f"CHECK burnt-out parts grew from {before['burnt']:.1f} to {after['burnt']:.1f} %. Lower whites, contrast or exposure, or take highlights down, unless a white background is the plan.")
    if after["black"] > before["black"] + 6:
        out.append(f"CHECK pure black grew from {before['black']:.0f} to {after['black']:.0f} %. Raise blacks or shadows, unless a silhouette or low key is the plan.")
    if after["chroma"] > max(before["chroma"] * 1.7, 0.05) and after["chroma"] > 0.11:
        out.append("CHECK colours are now much stronger than in the photo. On a phone this looks loud; try vibrance in place of saturation.")
    grey_now = after["grey"] or after["chroma"] < 0.012
    if "skin_hue" in before and "skin_hue" in after and not before["grey"] and not grey_now:
        turn = after["skin_hue"] - before["skin_hue"]
        if abs(turn) > 10 and min(before["skin_chroma"], after["skin_chroma"]) > 0.035:
            out.append(f"CHECK skin turned {abs(turn):.0f} degrees towards {'yellow or green' if turn > 0 else 'pink or red'}. Protect it: put {{\"not\": \"skin\"}} on the grade, or turn orange back with hsl.")
        if after["skin_chroma"] > before["skin_chroma"] * 1.45 and after["skin_chroma"] > 0.09:
            out.append("CHECK skin has become very colourful, as with a fake tan. Lower orange saturation in hsl.")
    if "pores" in before and "pores" in after and after["pores"] < before["pores"] * 0.6:
        out.append(f"CHECK only {after['pores'] / before['pores'] * 100:.0f} % of the skin texture is left, which looks like plastic. Lower smooth or denoise.")
    if "face" in after and after["face"] < before["face"] * 0.75:
        out.append("CHECK the face is clearly darker than before. The face is what people look at; lift it with an exposure step and a face mask.")
    return out + [n for n in photo.notes if n not in out]
