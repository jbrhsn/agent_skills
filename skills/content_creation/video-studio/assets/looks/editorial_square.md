---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1080x1080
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
| rule | rect | thin rule | 7 9 86 0.4 | fill=ink |
| kick | text | The experiment | 7 11 60 6 | size=3.5; fill=quiet; weight=700; align=left |
| head | text | Their practice scores *jumped* | 7 20 86 28 | size=10; fill=ink; accent=ai; font=display; weight=800; align=left |
| num | text | +48% | 7 50 86 38 | size=32; fill=ai; font=display; weight=900 |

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
| rule | rect | thin rule | 7 9 86 0.4 | fill=ink |
| head | text | Then the AI was *taken away* | 7 17 86 24 | size=8.6; fill=ink; accent=ai; font=display; weight=800; align=left |
| after | text | seventeen percent *worse* | 7 17 86 24 | size=8.6; fill=ink; accent=alone; font=display; weight=800; align=left |
| chart | bars | Practice = +48% ai; Test = -17% alone | 14 44 72 48 | size=3.8; shown=1 |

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
| line | text | The contest that matters tonight is *much smaller.* | 7 22 86 56 | size=12.5; fill=ground; accent=ai; font=display; weight=800; align=left |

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
| panel | rect | orange panel | 0 0 100 40 | fill=ai |
| kid | image | img_kid_stand.svg | 36 3 28 35 |  |
| a | text | Your kid against | 7 44 86 12 | size=8.0; fill=ink; accent=ai; font=display; weight=800; align=left |
| b | text | one *hard* question | 7 56 86 14 | size=10; fill=ink; accent=ai; font=display; weight=800; align=left |
| c | text | a very tempting shortcut | 7 76 86 18 | size=7.2; fill=ink; accent=ai; font=display; weight=800; align=left |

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
