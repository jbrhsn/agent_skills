---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1920x1080
look: editorial
captions: off
color-ground: "#F3EEE4"
color-ink: "#17140F"
color-ai: "#D9481C"
color-alone: "#1D4ED8"
color-quiet: "#6F695F"
color-paper: "#FFFFFF"
---

# Example

## Look

A moving magazine page: the voice sets the type. Big serif headlines, one thin rule, two accent colours.

## Beat 1: Practice

- transition_in: cut
- background: ground
- voiceover: "Their practice scores jumped forty eight percent."
- scene: The headline sets itself as it is spoken, then the number
- focus: +48%
- done: headline and a very large +48%

| layer | kind | content | box | style |
|---|---|---|---|---|
| rule | rect | thin rule | 6 12 88 0.5 | fill=ink |
| kick | text | The experiment | 6 14 40 7 | size=3.4; fill=quiet; weight=700; align=left |
| head | text | Their practice scores *jumped* | 6 24 48 44 | size=11.5; fill=ink; accent=ai; font=display; weight=800; align=left |
| num | text | +48% | 49 26 46 56 | size=33; fill=ai; font=display; weight=900 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | +-0.01s (3.97s) | rule | grow-right 0.6s | - |
| start | +-0.01s (3.97s) | head | speak-in | - |
| "scores" | | kick | fade-in | - |
| "forty" | | num | count-up 0.7s | sfx_rise.mp3 vol=0.2 |

## Beat 2: Test

- transition_in: push-left
- background: ground
- voiceover: "Then the AI was taken away, and they sat a test on the same kind of problems. They did seventeen percent worse than the students who never had it."
- scene: Headline, then the test bar falls under the line and the headline changes
- focus: the blue bar
- done: both bars and the second headline

| layer | kind | content | box | style |
|---|---|---|---|---|
| rule | rect | thin rule | 6 12 88 0.5 | fill=ink |
| head | text | Then the AI was *taken away* | 6 24 40 46 | size=10.5; fill=ink; accent=ai; font=display; weight=800; align=left |
| after | text | seventeen percent *worse* | 6 24 40 46 | size=10.5; fill=ink; accent=alone; font=display; weight=800; align=left |
| chart | bars | Practice = +48% ai; Test = -17% alone | 52 22 42 68 | size=3.8; shown=1 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | head | speak-in | - |
| "problems" | | head | lift-out | - |
| "seventeen" | | after | speak-in | - |
| "seventeen" | | chart | add 0.8s item=2 | sfx_thud_soft.mp3 vol=0.25 |
| "students" | | chart | pulse | - |

## Beat 3: Much smaller

- transition_in: color-flood
- background: ink
- voiceover: "But the contest that matters tonight is much smaller."
- scene: White words on black; nothing else moves
- focus: much smaller
- done: the whole sentence on black

| layer | kind | content | box | style |
|---|---|---|---|---|
| line | text | The contest that matters tonight is *much smaller.* | 10 24 80 52 | size=16; fill=ground; accent=ai; font=display; weight=800; align=left |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | +-0.01s (35.77s) | line | speak-in | - |

## Beat 4: One hard question

- transition_in: push-up
- background: ground
- voiceover: "It's your kid against one hard question, with a very tempting shortcut sitting right there."
- scene: A child on an orange panel, the sentence beside it, a bar sweeps behind shortcut
- focus: the word shortcut
- done: three lines of type, shortcut line on a blue bar

| layer | kind | content | box | style |
|---|---|---|---|---|
| panel | rect | orange panel | 0 0 34 100 | fill=ai |
| kid | image | img_kid_stand.svg | 6 18 22 74 |  |
| a | text | Your kid against | 40 14 54 20 | size=9.200000000000001; fill=ink; accent=ai; font=display; weight=800; align=left |
| b | text | one *hard* question | 40 34 54 24 | size=11.5; fill=ink; accent=ai; font=display; weight=800; align=left |
| c | text | a very tempting shortcut | 40 64 54 24 | size=8.5; fill=ink; accent=ai; font=display; weight=800; align=left |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | a | speak-in | - |
| "one" | | b | speak-in | - |
| "a very" | | c | speak-in | - |
| "sitting" | | c | highlight 0.4s fill=alone | - |
| "sitting" | | c | color-to 0.4s fill=paper | - |

## Assets

| file | what | how |
|---|---|---|
| img_kid_stand.svg | Child | draw |
| sfx_rise.mp3 | rise | sfx: comes with the look |
| sfx_thud_soft.mp3 | thud soft | sfx: comes with the look |
