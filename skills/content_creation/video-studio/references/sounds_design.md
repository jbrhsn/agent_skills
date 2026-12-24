# Writing a custom sound

A custom sound is a Python file that defines `make(d, rng, **params)` and returns `d` seconds of mono `(n,)` or stereo `(n, 2)` samples. The CLI handles level, fades, looping and MP3.

```python
from dsp import *

DURATION = 0.4      # optional defaults
CATEGORY = "game"   # "ui" and "ambient" are levelled by loudness, anything else by peak
LOOP = False

def make(d, rng, pitch=1.0):
    f = curve(d, [(0, 2400 * pitch), (1, 180 * pitch)], log=True)
    zap = saw(d, f, 20, 1.2) * decay(d, d * .9)
    hiss = highpass(noise(d, rng), 3000) * decay(d, .04)
    return reverb(zap + hiss * .4, rng, .4, .12)
```

Keyword arguments become `--set` parameters. Use `rng` for all randomness so that seeds work.

## Method

1. **Name the physics.** What hits, scrapes, blows or drips? How big is it, and what is it made of?
2. **Split it into layers.** Most sounds are a transient (first 5-20 ms), a body (the pitch or material) and a tail (decay, room).
3. **Give each layer its own band and envelope.** Layers sharing both turn to mud.
4. **Add irregularity.** Vary time, pitch and level by 3-10%. Perfect repetition is what sounds fake.
5. **Glue with a short `reverb`.**

## Which tool for which sound

| Sound | Build it from |
|---|---|
| Wood, metal, glass, plastic hits | `modal` with inharmonic freqs + short `noise` burst. Longer decay = metal or glass, shorter = wood or plastic |
| Bells, chimes, alerts | `fm` with a decaying index, or `modal` |
| Air, whoosh, wind, breath | `sweep(noise(...), f_curve, width)`; width 0.2 whistles, 1.5+ is airy |
| Bass hits, explosions | `sine` with a falling pitch curve + `drive` + low-passed noise |
| Lasers, power-ups, coins | `saw` or `sine` with a fast log pitch curve, or stepped notes |
| Rain, fire, gravel, debris | Hundreds of tiny `place`d grains with random time, pitch and gain |
| Engines, motors, hum | `saw` at 40-150 Hz + slow `drift` on pitch + band-passed noise |
| Creaks, scrapes | Irregular pulse train through resonant filters (see `door_creak`) |

`scripts/presets.py` has 29 worked examples. Copy the closest one and change it.

## Toolkit (`scripts/dsp.py`)

- **Curves:** `curve(sec, points, log)`, `decay(sec, t60, attack)`, `drift(sec, rng, rate, lo, hi)`
- **Sources:** `sine`, `saw`, `fm`, `noise(sec, rng, "white"|"pink"|"brown")`, `modal(sec, freqs, t60s, amps, rng)`
- **Filters:** `lowpass`, `highpass`, `bandpass`, `sweep(x, f, width)`
- **Space and level:** `stereo(x, pan)`, `reverb(x, rng, t60, mix, dark)`, `drive(x, amount)`, `norm`, `fade`
- **Assembly:** `silence(sec)`, `place(buf, x, at, gain, pan)`, `fit(x, n)`

`np` and `signal` (SciPy) come with the import. Arrays that you add must have equal length: build them all with the same `sec`, or use `place`.

## Common faults

- **Clicks at the edges:** the layer starts or stops abruptly. Use `fade` or an attack of 1 ms or more.
- **Pitch sweeps that sound slow:** use `log=True` for frequencies.
- **Boom that vanishes on a phone:** add `drive`, or a layer at 150-400 Hz.
- **Harshness:** too much at 2-5 kHz. Low-pass it or shorten that layer.
- **Late feel:** the loudest moment of a UI sound should be within about 20 ms of the start.
