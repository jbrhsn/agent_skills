"""Find people, subject, skin and sky, and build the masks that limit a step to part of the photo."""
import cv2
import numpy as np

from core import ASSETS, blur, guided, hex_rgb, hue_of, luma, perceptual, px, resize_long, smooth, stop, srgb_encode, to_oklab, tools_root, transform

KEYS = {
    "subject": "true: the main subject", "background": "true: everything else", "face": "true: all faces; a number: that face, 0 is the largest",
    "skin": "true: skin of the people found", "eyes": "true: the eyes", "mouth": "true: lips and teeth", "sky": "true: the sky",
    "light": "[lo, hi]: brightness range 0-1, soft edges", "color": "'orange', degrees, '#hex', or [x, y] to pick from the photo", "range": "how wide color reaches, 10-90, default 35",
    "radial": "[x, y, r] or [x, y, rx, ry, angle]: full inside, soft edge", "linear": "[x0, y0, x1, y1]: nothing at the first point, full at the second",
    "box": "[x0, y0, x1, y1]", "polygon": "[[x, y], ...]", "invert": "true: turn the finished mask around", "feather": "soften the edge, fraction of the long edge, such as 0.01",
    "any": "[mask, mask]: joined", "not": "a mask to take away",
}


def _gray(h, w, v=1.0):
    return np.full((h, w), v, np.float32)


def grid(shape):
    h, w = shape
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    return x + 0.5, y + 0.5


def display(img):
    return (srgb_encode(img)[..., ::-1] * 255).astype(np.uint8)


# ---------- finders ----------

def find_faces(img):
    """Faces, largest first. All positions are fractions of the width and height; size is the face height as a fraction of the long edge."""
    h, w = img.shape[:2]
    # A face in deep shadow is found on a brightened copy.
    y = float(np.median(perceptual(luma(img[::8, ::8]))))
    versions = [img] + ([img * (0.45 / max(y, 0.05)) ** 2.2] if y < 0.33 else [])
    net, found = None, []
    for v in versions:
        for edge in (320, 640, 1280):
            s = display(resize_long(v, edge))
            size = (s.shape[1], s.shape[0])
            if net is None:
                net = cv2.FaceDetectorYN.create(str(ASSETS / "models" / "face_yunet.onnx"), "", size, 0.72, 0.3, 200)
            net.setInputSize(size)
            for f in (lambda r: r if r is not None else [])(net.detect(s)[1]):
                found.append((float(f[-1]), f[:14].reshape(7, 2) / size))
    found.sort(key=lambda f: -f[0])
    faces = []
    for score, p in found:
        x0, y0 = p[0]
        bw, bh = p[1]
        c = np.array([x0 + bw / 2, y0 + bh / 2])
        if any(abs(c[0] - f["center"][0]) < 0.5 * max(bw, f["box"][2]) and abs(c[1] - f["center"][1]) < 0.5 * max(bh, f["box"][3]) for f in faces):
            continue
        pts = p[2:] * (w, h)
        eyes = float(np.linalg.norm(pts[0] - pts[1]))
        faces.append({"center": c, "box": np.array([x0, y0, bw, bh]), "size": float(bh * h / max(h, w)), "score": score,
                      "points": {k: p[i] for k, i in (("eye1", 2), ("eye2", 3), ("nose", 4), ("mouth1", 5), ("mouth2", 6))},
                      "angle": float(np.degrees(np.arctan2(*(pts[1] - pts[0])[::-1]))), "profile": bool(eyes < 0.27 * bw * w)})
    faces.sort(key=lambda f: -f["size"])
    # Very small finds next to a large face are mostly leaves and folds.
    return [f for f in faces if f["size"] > max(0.012, 0.12 * faces[0]["size"]) or f["score"] > 0.9]


def model_file():
    p = tools_root() / "assets" / "models" / "photo-studio" / "isnet_general.onnx"
    return p if p.is_file() else None


def subject_mask(photo):
    """The main subject, 0-1. Kept on disk, because it takes seconds; made before the geometry, so a new straightening angle does not need it again."""
    model = model_file()
    store = photo.cache_file("subject" if model else "subject_rough")
    if store and store.exists():
        m = cv2.imread(str(store), cv2.IMREAD_GRAYSCALE).astype(np.float32) / 255
    else:
        small = resize_long(photo.source, 1600)
        y = float(np.median(perceptual(luma(small))))
        seen = display(small * (0.4 / max(y, 0.05)) ** 2.2 if y < 0.25 else small)
        if model:
            m = _network(seen, model)
        else:
            m = _grabcut(seen, find_faces(small))
        if store:
            cv2.imwrite(str(store), (m * 255).astype(np.uint8))
    if not model:
        photo.note("CHECK the subject mask is a rough one. For a clean edge, run setup.py --subject (179 MB) and render again.")
    h, w = photo.source.shape[:2]
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    guide = perceptual(luma(np.clip(photo.source, 0, 1)))
    fine = np.clip(guided(guide, m, 0.003, 1e-4), 0, 1)
    edge = smooth(0.02, 0.2, m) * smooth(0.98, 0.8, m)  # refine only the edge, so the inside stays solid
    m = m * (1 - edge) + fine * edge
    return np.clip(transform(m, photo.geometry), 0, 1).astype(np.float32)


def _network(seen, model):
    """The model looks three times: at the photo, at its mirror image and closer up. Together they catch arms and light clothes that one look misses."""
    net = cv2.dnn.readNet(str(model))

    def run(x):
        net.setInput(cv2.dnn.blobFromImage(cv2.resize(x, (1024, 1024), interpolation=cv2.INTER_AREA), 1 / 255.0, (1024, 1024), (127.5,) * 3, True))
        out = np.clip(net.forward(net.getUnconnectedOutLayersNames())[0].reshape(1024, 1024), 0, 1)
        return cv2.resize(out, x.shape[1::-1], interpolation=cv2.INTER_LINEAR)
    m = np.maximum(run(seen), run(seen[:, ::-1].copy())[:, ::-1])
    h, w = m.shape
    ys, xs = np.where(m > 0.5)
    if len(ys):
        x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
        mx, my = int((x1 - x0) * 0.18 + w * 0.02), int((y1 - y0) * 0.18 + h * 0.02)
        x0, x1, y0, y1 = max(0, x0 - mx), min(w, x1 + mx), max(0, y0 - my), min(h, y1 + my)
        if (x1 - x0) * (y1 - y0) < 0.75 * h * w and min(x1 - x0, y1 - y0) > 64:
            m[y0:y1, x0:x1] = np.maximum(m[y0:y1, x0:x1], run(seen[y0:y1, x0:x1].copy()))
    return m


def _grabcut(seen, faces):
    s = cv2.resize(seen, None, fx=400 / max(seen.shape[:2]), fy=400 / max(seen.shape[:2]), interpolation=cv2.INTER_AREA)
    h, w = s.shape[:2]
    g = np.full((h, w), cv2.GC_PR_BGD, np.uint8)
    if faces:
        for f in faces[:4]:
            (cx, cy), (bw, bh) = f["center"], f["box"][2:]
            cv2.rectangle(g, (int((cx - 1.7 * bw) * w), int((cy + 0.6 * bh) * h)), (int((cx + 1.7 * bw) * w), h), int(cv2.GC_PR_FGD), -1)
            cv2.ellipse(g, (int(cx * w), int(cy * h)), (int(bw * 0.8 * w), int(bh * 0.85 * h)), 0, 0, 360, int(cv2.GC_PR_FGD), -1)
            cv2.ellipse(g, (int(cx * w), int(cy * h)), (int(bw * 0.4 * w), int(bh * 0.45 * h)), 0, 0, 360, int(cv2.GC_FGD), -1)
    else:
        cv2.ellipse(g, (w // 2, h // 2), (int(w * 0.32), int(h * 0.36)), 0, 0, 360, int(cv2.GC_PR_FGD), -1)
    g[:3], g[:, :3], g[:, -3:] = 0, 0, 0
    cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    m = np.isin(g, (1, 3)).astype(np.float32)
    return cv2.resize(cv2.GaussianBlur(m, (0, 0), 1.2), seen.shape[1::-1], interpolation=cv2.INTER_LINEAR)


def ellipse(shape, cx, cy, rx, ry, angle=0.0, soft=0.35):
    """Pixel positions and radii; 1 inside, falling to 0 at the edge."""
    x, y = grid(shape)
    a = np.radians(angle)
    dx, dy = x - cx, y - cy
    u, v = (dx * np.cos(a) + dy * np.sin(a)) / max(rx, 1), (-dx * np.sin(a) + dy * np.cos(a)) / max(ry, 1)
    return smooth(1.0, max(0.0, 1 - soft), np.sqrt(u * u + v * v))


def face_mask(photo, which=None, grow=1.0):
    h, w = photo.shape
    out = _gray(h, w, 0)
    for f in photo.faces if which is None else photo.faces[which:which + 1]:
        (cx, cy), (bw, bh) = f["center"] * (w, h), f["box"][2:] * (w, h)
        out = np.maximum(out, ellipse((h, w), cx, cy, bw * 0.56 * grow, bh * 0.56 * grow, f["angle"], 0.3))
    return out


def skin_mask(photo):
    """Each person's own skin colour, sampled from the cheeks and forehead, so it fits every skin tone."""
    h, w = photo.shape
    if not photo.faces:
        photo.note("CHECK no face was found, so the skin mask is empty. Use a radial or color mask instead.")
        return _gray(h, w, 0)
    lab = to_oklab(np.maximum(photo.base, 0))
    lab = cv2.GaussianBlur(lab, (0, 0), max(1.0, 0.0012 * max(h, w)))
    if len(photo.faces) and float(np.median(np.hypot(lab[::6, ::6, 1], lab[::6, ::6, 2]))) < 0.004:
        return face_mask(photo) * smooth(0.02, 0.12, lab[..., 0])
    out = _gray(h, w, 0)
    person = None
    if model_file() or (photo.cache_file("subject") and photo.cache_file("subject").exists()):
        person = photo.mask("subject")
    for f in photo.faces[:12]:
        (cx, cy), (bw, bh) = f["center"] * (w, h), f["box"][2:] * (w, h)
        e = ellipse((h, w), cx, cy, bw * 0.4, bh * 0.4, f["angle"], 0.1) > 0.5
        if e.sum() < 30:
            continue
        inside = lab[e]
        bright = inside[inside[:, 0] >= np.percentile(inside[:, 0], 35)]  # leaves out brows, beard and nostrils
        mid = np.median(bright, axis=0)
        d = np.hypot((lab[..., 1] - mid[1]) / 0.030, (lab[..., 2] - mid[2]) / 0.038)
        same = np.exp(-0.5 * np.maximum(d - 0.6, 0) ** 2) * smooth(mid[0] * 0.38, mid[0] * 0.68, lab[..., 0])
        near = ellipse((h, w), cx, cy + bh * 0.35, bw * 1.0, bh * 1.15, 0, 0.35)
        whole = near if person is None else np.maximum(near, ellipse((h, w), cx, cy + bh * 1.5, bw * 4, bh * 4, 0, 0.3)) * person
        out = np.maximum(out, same * whole)
    out *= 1 - 0.95 * np.maximum(eyes_mask(photo), mouth_mask(photo))
    return np.clip(guided(lab[..., 0], out, 0.003, 4e-4), 0, 1)


def eyes_mask(photo, grow=1.0):
    h, w = photo.shape
    out = _gray(h, w, 0)
    for f in photo.faces:
        a, b = f["points"]["eye1"] * (w, h), f["points"]["eye2"] * (w, h)
        d = max(float(np.linalg.norm(a - b)), f["box"][2] * w * 0.3)
        middle = f["center"][0] * w
        for e in ([min((a, b), key=lambda p: abs(p[0] - middle))] if f["profile"] else (a, b)):  # from the side, only one eye is really there
            out = np.maximum(out, ellipse((h, w), e[0], e[1], d * 0.25 * grow, d * 0.13 * grow, f["angle"], 0.4))
    return out


def mouth_mask(photo):
    h, w = photo.shape
    out = _gray(h, w, 0)
    for f in photo.faces:
        a, b = f["points"]["mouth1"] * (w, h), f["points"]["mouth2"] * (w, h)
        d = float(np.linalg.norm(a - b))
        c = (a + b) / 2
        n = c - f["points"]["nose"] * (w, h)
        c = c + n * 0.12
        out = np.maximum(out, ellipse((h, w), c[0], c[1], d * 0.6, max(d * 0.34, 0.09 * f["box"][3] * h), f["angle"], 0.35))
    return out


def _find_sky(img8):
    """Try many edge strengths; each gives a border below the top edge. Keep the border that splits the photo into the two most different, most even parts, then let colour refine it."""
    k = 420 / max(img8.shape[:2])
    s = cv2.resize(img8, None, fx=k, fy=k, interpolation=cv2.INTER_AREA)
    h, w = s.shape[:2]
    lab = cv2.cvtColor(s.astype(np.float32) / 255, cv2.COLOR_BGR2LAB)
    g = cv2.GaussianBlur(lab, (0, 0), 1.2)
    grad = np.sqrt(sum(cv2.Sobel(g[..., i], cv2.CV_32F, dx, 1 - dx) ** 2 for i in range(3) for dx in (0, 1)))
    rows, best, found = np.arange(h)[:, None], 1.2, None
    r = max(2, w // 60)
    for t in np.geomspace(4, 160, 28):
        hit = grad > t
        hit[:2] = False
        end = np.where(hit.any(axis=0), hit.argmax(axis=0), h)
        end = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(end, r, mode="edge"), 2 * r + 1), axis=1)
        far = w // 6
        wide = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(end, far, mode="edge"), 2 * far + 1), axis=1)
        end = np.where(end > wide + h * 0.12, wide, end)  # a few columns that slip through a soft horizon stop where their neighbours do
        m = rows < end[None]
        if not 0.03 < m.mean() < 0.97:
            continue
        up, down = lab[m], lab[~m]
        if up[:, 0].mean() < down[:, 0].mean() or up[:, 0].mean() < 22:  # a sky is brighter than the land
            continue
        cu, cd = np.cov(up.T), np.cov(down.T)
        spread = 2 * np.cbrt(max(np.linalg.det(cu), 0)) + np.cbrt(max(np.linalg.det(cd), 0)) + 2 * np.linalg.eigvalsh(cu)[-1] + np.linalg.eigvalsh(cd)[-1]
        score = float((((up.mean(axis=0) - down.mean(axis=0)) * (1, 1.5, 1.5)) ** 2).sum() / max(spread, 1e-3))
        if score > best:
            best, found = score, m
    if found is None:
        return None
    g = np.where(found, cv2.GC_PR_FGD, cv2.GC_PR_BGD).astype(np.uint8)
    solid = cv2.erode(np.pad(found.astype(np.uint8), ((9, 0), (0, 0)), constant_values=1), np.ones((9, 5), np.uint8))[9:]
    g[solid > 0] = cv2.GC_FGD
    g[min(h - 8, int(np.where(found.any(axis=1))[0].max()) + h // 25):] = cv2.GC_BGD
    cv2.setRNGSeed(1)
    cv2.grabCut(s, g, None, np.zeros((1, 65)), np.zeros((1, 65)), 3, cv2.GC_INIT_WITH_MASK)
    return np.isin(g, (1, 3)).astype(np.float32)


def sky_mask(photo):
    """The sky, clouds and gaps between branches included."""
    m = _find_sky(display(np.clip(resize_long(photo.base, 840), 0, 1)))
    if m is None:
        photo.note("CHECK no sky was found. If there is one, use a linear mask from the horizon up instead.")
        return np.zeros(photo.shape, np.float32)
    h, w = photo.shape
    m = cv2.resize(m, (w, h), interpolation=cv2.INTER_LINEAR)
    m = np.clip(guided(perceptual(luma(np.clip(photo.base, 0, 1))), m, 0.008, 5e-4), 0, 1)
    return smooth(0.2, 0.8, m)


# ---------- specs ----------

def build(photo, spec):
    """A name such as "subject", or a dict; every key in it narrows the mask further."""
    if spec is None:
        return _gray(*photo.shape)
    if isinstance(spec, str):
        spec = {spec: True}
    if not isinstance(spec, dict):
        stop(f"{getattr(photo, 'asking', '')}a mask is a name or an object, not {spec!r}.")
    unknown = set(spec) - set(KEYS)
    if unknown:
        stop(f"{getattr(photo, 'asking', '')}unknown mask key {', '.join(unknown)}. Known: {', '.join(KEYS)}.")
    h, w = photo.shape
    edge = max(h, w)
    out = _gray(h, w)

    def found(name, make):
        if name not in photo._masks:
            photo._masks[name] = make()
        return photo._masks[name]
    try:
        for key, v in spec.items():
            if v is False or v is None or key in ("invert", "feather", "range"):
                continue
            if key == "subject":
                m = found("subject", lambda: subject_mask(photo))
            elif key == "background":
                m = 1 - found("subject", lambda: subject_mask(photo))
            elif key == "face":
                m = face_mask(photo, None if v is True else int(v))
                if not photo.faces:
                    photo.note("CHECK no face was found, so the face mask is empty. Use a radial mask instead.")
            elif key == "skin":
                m = found("skin", lambda: skin_mask(photo))
            elif key == "eyes":
                m = eyes_mask(photo)
            elif key == "mouth":
                m = mouth_mask(photo)
            elif key == "sky":
                m = found("sky", lambda: sky_mask(photo))
            elif key == "light":
                y = blur(perceptual(luma(photo.img)), 0.0015)
                lo, hi = v
                m = (smooth(lo - 0.1, lo + 0.05, y) if lo > 0 else 1) * (smooth(hi + 0.1, hi - 0.05, y) if hi < 1 else 1) * _gray(h, w)
            elif key == "color":
                m = _color(photo, v, spec.get("range", 35))
            elif key == "radial":
                rx, ry, angle = (v[2], v[2], 0) if len(v) == 3 else (v[2], v[3], v[4] if len(v) > 4 else 0)
                m = ellipse((h, w), v[0] * w, v[1] * h, rx * edge, ry * edge, angle, 0.75)
            elif key == "linear":
                x, y = grid((h, w))
                dx, dy = (v[2] - v[0]) * w, (v[3] - v[1]) * h
                m = smooth(0, 1, ((x - v[0] * w) * dx + (y - v[1] * h) * dy) / max(dx * dx + dy * dy, 1))
            elif key == "box":
                m = _gray(h, w, 0)
                m[int(v[1] * h):int(np.ceil(v[3] * h)), int(v[0] * w):int(np.ceil(v[2] * w))] = 1
            elif key == "polygon":
                m = _gray(h, w, 0)
                cv2.fillPoly(m, [(np.array(v) * (w, h)).astype(np.int32)], 1.0, cv2.LINE_AA)
            elif key == "any":
                m = _gray(h, w, 0)
                for part in v:
                    m = np.maximum(m, build(photo, part))
            elif key == "not":
                m = 1 - build(photo, v)
            out = out * m
    except (TypeError, IndexError, ValueError) as e:
        stop(f"{getattr(photo, 'asking', '')}mask key '{key}' needs {KEYS[key]}; got {v!r} ({e}).")
    if spec.get("feather"):
        out = blur(out, spec["feather"])
    if spec.get("invert"):
        out = 1 - out
    return np.clip(out, 0, 1).astype(np.float32)


def _color(photo, v, reach):
    h, w = photo.shape
    lab = to_oklab(np.maximum(photo.img, 0))
    lab = cv2.GaussianBlur(lab, (0, 0), max(0.8, 0.001 * max(h, w)))
    C, H = np.hypot(lab[..., 1], lab[..., 2]), np.degrees(np.arctan2(lab[..., 2], lab[..., 1]))
    if isinstance(v, (list, tuple)):
        r, cx, cy = px(photo.img, 0.004, 2), int(v[0] * w), int(v[1] * h)
        want = np.median(lab[max(0, cy - r):cy + r, max(0, cx - r):cx + r].reshape(-1, 3), axis=0)
    elif isinstance(v, str) and v.startswith("#"):
        want = to_oklab(hex_rgb(v)[None])[0]
    else:
        off = np.abs((H - hue_of(v) + 180) % 360 - 180)
        return smooth(reach, reach * 0.5, off) * smooth(0.015, 0.045, C)
    d = np.sqrt(((lab[..., 0] - want[0]) * 0.45) ** 2 + (lab[..., 1] - want[1]) ** 2 + (lab[..., 2] - want[2]) ** 2)
    return smooth(reach / 350, reach / 900, d)
