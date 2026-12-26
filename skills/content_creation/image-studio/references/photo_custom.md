# Your own step in Python

When no step does what you have in mind, write it. This is not a last resort: double exposure, light leaks, split toning by distance, tilt-shift, colour separation, halftone or a mirrored sea are twenty lines each.

Put a file next to the recipe:

```python
# edits/NAME/leak.py
import numpy as np
from core import blur, luma, perceptual, smooth

def edit(img, photo, strength=0.6, color=(1.0, 0.35, 0.08)):
    h, w = img.shape[:2]
    y, x = np.mgrid[0:h, 0:w].astype(np.float32)
    x, y = x / w, y / h
    leak = np.exp(-((x - 1.02) / 0.22) ** 2) * (0.6 + 0.4 * np.sin(y * 5 + 1))
    leak = leak * (1 - 0.7 * photo.mask("face"))             # keep the face clean
    return img + leak[..., None] * np.array(color, np.float32) * strength
```

```json
[{"op": "python", "file": "leak.py", "args": {"strength": 0.5}}]
```

- **`img`** is float32, height x width x 3, RGB, in **linear light**: 1.0 is white, more is possible, middle grey is 0.18. Return the same shape. Light adds and multiplies here as in reality.
- **For brightness as the eye sees it** use `perceptual(luma(img))`, 0-1. For colour work, `to_oklab(img)` and `from_oklab(lab)`: lightness, green to red, blue to yellow.
- **`photo.mask(spec)`** gives every mask from the recipes, height x width, 0-1. `photo.faces` is a list with `center`, `box`, `size` and `points` as fractions. `photo.base` is the photo before any step.
- **From `core`**: `blur(a, radius)` and `guided(guide, a, radius, eps)` with radius as a fraction of the long edge, `smooth(lo, hi, a)` for soft steps, `luma`, `perceptual`, `to_oklab`, `from_oklab`. NumPy as `np` and OpenCV as `cv2` are installed. Nothing else is, and little else is needed.
- **Sizes as fractions** of `max(h, w)`, not in pixels, or the export will not look like the proof. Random patterns need a fixed seed.
- `mask`, `amount`, `off` and `why` work as with any step.

The file runs on the user's computer with the user's rights. Keep it to calculating with the picture, and read a file from somebody else before you use it.
