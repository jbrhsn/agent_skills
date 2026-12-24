# Sound effects

Two engines write the same kind of file:

| | Code synthesis | AI model (optional) |
|---|---|---|
| Good for | UI, notifications, whooshes, risers, impacts, glitches, retro game sounds | Anything that should pass as a recording: thunder, rain, animals, crowds, doors, footsteps, machines |
| Weak at | Realism | Exact timing and pitch, very short clicks, matching sets |
| Cost | None | About 1.2 GB download, license terms, slower |

Choose by what the sound must do. If the user wants realism, go straight to the AI engine: in user testing, synthesized nature sounds came across as fake, thunder above all.

Write output into the user's project.

## Setup

Run `bash SKILL/scripts/setup.sh --check --for sounds` as SKILL.md, section 2, shows.

### AI engine (once, only when needed)

Run `assets/tools/venv/bin/python SKILL/scripts/sfx.py ai-setup` and show the user the size and license it prints. The license limits commercial use and accepting it is the user's decision, so run `assets/tools/venv/bin/python SKILL/scripts/sfx.py ai-setup --accept-license` only after they say yes. If they decline, use synthesis and be plain about the realism. The first AI sound downloads the model and needs network access. The engine goes in `assets/tools/sound-effects-ai/` and the model in `assets/models/huggingface/`; copies already in the user's cache folder are reused.

## Workflow

1. **Pin down the sound.** What makes it, how long, and where it plays. Look in the project for existing audio names and formats before inventing any. Ask only if the answer changes the sound.
2. **Pick the engine** from the table above. For AI, see "AI sounds" below. For code, try a preset first: run `assets/tools/venv/bin/python SKILL/scripts/sfx.py list`, then `assets/tools/venv/bin/python SKILL/scripts/sfx.py list PRESET` for its parameters.

   ```bash
   assets/tools/venv/bin/python SKILL/scripts/sfx.py render whoosh -o out/whoosh.mp3 -d 0.6 --set bright=1.3 direction=-1
   assets/tools/venv/bin/python SKILL/scripts/sfx.py render rain -o out/rain.wav -d 20 --loop --set intensity=0.8
   ```

3. **No preset fits: write a custom sound.** Read `references/sounds_design.md`, then run `assets/tools/venv/bin/python SKILL/scripts/sfx.py custom my_sound.py -o out.mp3`.
4. **Read the report and fix problems.** You cannot hear the result, so the report is your ears (below).
5. **Give the user 2 or 3 takes** when the sound matters: `--variants 3`. Let them pick, then refine from that one: the report names its seed, and `--seed 2` makes it again. Add `--play` only if they are at the machine and want to hear it.

Several files at once: put a list in JSON and run `assets/tools/venv/bin/python SKILL/scripts/sfx.py batch sounds.json --outdir assets/sfx`.

```json
[
  {"preset": "click", "file": "click.mp3"},
  {"preset": "footsteps", "file": "gravel.mp3", "params": {"surface": "gravel"}, "variants": 4},
  {"custom": "laser.py", "file": "laser.mp3", "duration": 0.4},
  {"ai": "TrackType: SFX, a dog barking twice in a yard", "file": "dog.mp3", "duration": 2}
]
```

## AI sounds

```bash
assets/tools/venv/bin/python SKILL/scripts/sfx.py ai "TrackType: SFX, close lightning strike with a sharp crack, then long rolling thunder over open hills, field recording" -o out/thunder.mp3 -d 12 --variants 3
assets/tools/venv/bin/python SKILL/scripts/sfx.py ai "TrackType: SFX, steady heavy rain on leaves, close stereo field recording" -o out/rain.wav -d 30 --loop
```

- **Prompt in this order:** the source, the action, then the recording (mic distance, room, field recording). Start with `TrackType: SFX`. Describe one sound, not a scene, unless a scene is wanted.
- **Set `-d` to the natural length.** A door slam at 10 s gets filler. The maximum is 120 s.
- **Always make several takes.** Results vary a lot by seed, and you cannot hear which is best. Give the user 3 and let them choose.
- **Unwanted content** (music, voices, birds): `--avoid "music, voices"`. This takes about twice as long.
- **Timing matters?** Make a guide with a preset or custom sound, then add realism: `--from guide.wav --strength 0.7`. Lower keeps the guide's shape, higher sounds more natural.
- **Loops:** use steady textures only. A single event, such as one thunderclap, will not loop.

## Reading the report

- **level** is loudness over time. Check the shape: a click starts at full and falls, a riser climbs, a whoosh swells and fades.
- **tone** is brightness over time, low to high. A rising sound should climb.
- **energy** is the split by frequency band. Energy only below 80 Hz is inaudible on phones and laptops.
- **WARNING** lines are likely defects. Fix them, or say why the case is intended (a sub drop is meant to be low).

A clean report means there are no technical faults, not that it sounds good. Say that you have not heard it and ask the user to listen. Translate feedback into parameters: "harsh", or a wish for something soft = lower `bright` (1 is normal, 0.6 clearly duller); "thin" = lower `pitch` or add low end; "too long" = shorter `-d`; "fake" = more randomness and layers.

## Things that bite

- **MP3 adds about 25-50 ms of silence at the edges.** That makes a gap in loops and a slight delay on clicks. For loops and latency-critical UI sounds, use a `.wav` output name or add `--wav`, and tell the user why.
- **Loudness is set by category:** UI at -17 LUFS, ambience at -24 LUFS, the rest at -1.5 dBFS peak. Override with `--lufs` or `--peak`. Lower a sound in the player rather than re-rendering it.
- **Repeated sounds** such as footsteps and clicks get tiring if identical. Render variants and have the app pick one at random.
- **Limits.** Code synthesis cannot do animals, voices, crowds or complex machines convincingly. Use the AI engine, or if the user declined it, suggest a recorded CC0 sample. Neither engine does speech.
