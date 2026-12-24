# A film without a voice

Music, effects and pictures carry it, with a few words on screen at most. Common for Shorts that show one change. The settings say `voiceover: none`; no recording, script or `words` step is needed, and there are no captions or subtitles.

A finished one to read for timing and structure: `assets/looks/no_voice_vertical.md` (two stages in the dark, 17.6 s, cues on the beat and the drop).

## 1. Settle the story first

There is no script to follow, so write one line per beat before drawing anything and show it to the user with the sample: what the viewer sees, and what they understand from it. The test: with the sound off, a stranger can retell it. Then:

- The first frame shows the whole situation, without a title.
- One question the viewer can see (will it break, who is ahead, how far does it get) and the answer near the end.
- One change that goes on in small steps. It replaces the voice as the reason to keep watching.
- Words: two labels, a counter, one closing line. If a beat needs a sentence to be understood, the picture is wrong.

## 2. Time it to the music

Ask the user for the music, or for its mood and tempo if they have none yet; do not pick a track yourself. Put it in `assets/` as it is, named like `music_candle.mp3` or `.wav`, write that name after `music:` in the settings (`start` leaves `none` there), and give it a row in the Assets table. Then measure it:

```bash
assets/tools/venv/bin/python SKILL/scripts/storyboard.py music --audio VIDEO/storyboard/assets/music_name.mp3
```

It prints the level over time, the tempo with the times of the bars, the turns (drops, breaks) and the strongest hits. You cannot hear it: say so, and ask the user whether the moments you picked are the right ones.

- The biggest change in the picture goes on the biggest turn. The quiet just before it is the place to hold still.
- Beats of the film start on bars. Repeated actions (steps, impacts, items that pile up) fall on the beat, every one or every second.
- Choose the length to suit the music: end on a bar, or where it dies away. The music is faded out over the last 1.5 s, and starts again if it is shorter than the film.

**No music yet?** Plan with `hold: 3s` and effects, and leave `music: none` or the coming file's name. When the file arrives, move the holds and cues onto it before the clips are approved.

## 3. Write the beats

```
- voiceover: none
- hold: until music 9.8s
```

`hold` is a length (`3s`) or the moment of the music at which the beat ends. Beats follow each other without gaps, so a changed length moves everything after it, except what is tied to the music.

| at | means |
|---|---|
| `start +0.8s`, `end -0.5s` | counted from the beat |
| `music 9.8s` | that moment of the music. It starts with the film, so this is also the film's time |

`"spoken words"` and `speak-in` need a voice. For headlines use `words-in`, `lift-in` or `type-in`. The box that captions would fill is free; the app's buttons still cover the bottom 20% in a vertical film.

Something that grows or wears down must change its shape, not only its size. Draw 3-6 stages as separate SVGs in the same box and swap them on the beat with `cut-out` for the old and `cut-in` for the new in the same moment (a fade shows both at once). Put both stages in the layer table of the beat in which they swap. Neighbouring stages must differ clearly at phone size; scaling one picture with `move-to` looks like a zoom. Draw every stage in the same `viewBox` with the ground at its bottom edge, and as one whole picture (the plant with its flower, the candle with wick and flame), so that nothing floats or comes apart.

For an end card over a dimmed scene, leave out any counter or band text that would sit behind the words: dimmed text still shows through. In a stage lit by a lamp, centre the light on the object that changes, not on the frame.

A slow, even change over the whole film (a counter running, a shape turning) is easiest as one or two long beats with a `drawing` layer or a `text` with `count-up 8s`.

## 4. Sound

The music plays at full level and the effects lie on top. Effects matter more than under a voice: give every impact, landing and step its sound, in two or three versions if it repeats often. An effect plays to its own end, also into the next beat; for one that must stop, such as a crackle or a drip, use a short recording or `fit`. `music: duck` before a big effect, `music: stop` for one short silence, `music: swell` at the end.
