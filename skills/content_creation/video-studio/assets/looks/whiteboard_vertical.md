---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1080x1920
look: whiteboard
max-still: 3
color-ground: "#FDFDFB"
color-ink: "#22252B"
color-ai: "#C26A00"
color-alone: "#1F5FBF"
color-quiet: "#6F6C66"
color-paper: "#FFFFFF"
---

# Example

## Look

Marker on a white board, in a vertical frame with captions.

## Beat 1: Practice up

- transition_in: cut
- background: ground
- voiceover: "A group of students got an AI helper for math practice. Their practice scores jumped forty eight percent."
- scene: A student gets a laptop with an AI, then a bar is drawn
- focus: the bar
- done: one tall bar with +48% and the student cheering

| layer | kind | content | box | style |
|---|---|---|---|---|
| kid | figure | stand calm | 4 34 36 28 |  |
| title | text | Math practice | 10 9 80 8 | size=5.4; fill=ink; font=display |
| laptop | image | img_laptop_open.svg | 42 40 46 16 |  |
| chart | bars | Practice = +48% ai; Test = -17% alone | 40 19 50 43 | size=2.7; shown=0 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | title | wipe-in 0.8s | sfx_marker.mp3 fit vol=0.2 |
| "AI" | | laptop | draw-in 0.9s | sfx_marker.mp3 fit vol=0.2 |
| "math" | | kid | pose-to pose=wave happy | - |
| "Their" | | laptop | fade-out | - |
| "scores" | | chart | draw-in 0.3s | sfx_marker.mp3 fit vol=0.2 |
| "jumped" | | chart | add 0.9s item=1 | sfx_marker.mp3 fit vol=0.2 |
| "percent" | | kid | pose-to pose=cheer happy | - |

## Beat 2: Test down

- transition_in: carry
- background: ground
- voiceover: "Then the AI was taken away, and they sat a test on the same kind of problems. They did seventeen percent worse than the students who never had it."
- scene: The test bar is drawn below the line and the student slumps
- focus: the blue bar
- done: both bars, student slumped

| layer | kind | content | box | style |
|---|---|---|---|---|
| kid | same | 1.kid |  |  |
| title | same | 1.title |  |  |
| chart | same | 1.chart |  |  |
| alone | text | Test, on their own | 10 9 80 8 | size=5.4; fill=alone; font=display |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "taken" | | kid | pose-to pose=shrug worried | - |
| "away" | | title | fade-out | - |
| "sat" | | alone | wipe-in 0.8s | sfx_marker.mp3 fit vol=0.2 |
| "kind" | | kid | pose-to pose=think calm | - |
| "seventeen" | | chart | add 0.7s item=2 | sfx_marker.mp3 fit vol=0.2 |
| "worse" | | kid | pose-to pose=slump sad | - |
| "students" | | chart | pulse | - |

## Assets

| file | what | how |
|---|---|---|
| img_laptop_open.svg | Laptop | draw |
| sfx_marker.mp3 | marker | sfx: comes with the look |
