---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1080x1080
look: whiteboard
captions: on
color-ground: "#FDFDFB"
color-ink: "#22252B"
color-ai: "#C26A00"
color-alone: "#1F5FBF"
color-quiet: "#6F6C66"
color-paper: "#FFFFFF"
---

# Example

## Look

Marker on a white board, in a square frame with captions.

## Beat 1: Hints

- transition_in: cut
- background: ground
- voiceover: "It gave hints, one step at a time, instead of handing over answers."
- scene: A chat in which the tutor answers with a question
- focus: the tutor's messages
- done: three messages in the window

| layer | kind | content | box | style |
|---|---|---|---|---|
| chat | chat | me: What's the answer?; ai: What have you tried so far?; me: I added first. | 8 7 84 70 | size=6.4; fill=ai |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | chat | add 0.6s item=1 | sfx_marker.mp3 fit vol=0.2 |
| "one" | | chat | add 0.9s item=2 | sfx_marker.mp3 fit vol=0.2 |
| "instead" | | chat | add 0.6s item=3 | sfx_marker.mp3 fit vol=0.2 |

## Beat 2: Back to zero

- transition_in: wipe-left
- background: ground
- voiceover: "So, problem solved? Take the AI away and test them. They scored about the same as the students who never had AI at all."
- scene: The hint group's line falls from practice to test
- focus: the end of the line
- done: line from +127% down to about 0 and an arrow at it

| layer | kind | content | box | style |
|---|---|---|---|---|
| title | text | Compared with students without AI | 6 5 88 10 | size=6; fill=ink; font=display |
| line | trend | Practice = +127%; Test = 0% | 8 18 64 60 | size=5; fill=ai; shown=1 |
| why | text | About the<br>same | 70 23 25 16 | size=6; fill=alone |
| at | arrow | from the words to the last point | 66 41 18 22 | dir=down-left; bend=-20; stroke=alone |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "away" | | line | add 1.2s item=2 | sfx_marker.mp3 fit vol=0.2 |
| "about" | | why | wipe-in 0.6s | sfx_marker.mp3 fit vol=0.2 |
| "students" | | at | draw-in 0.5s | sfx_marker.mp3 fit vol=0.2 |

## Assets

| file | what | how |
|---|---|---|
| sfx_marker.mp3 | marker | sfx: comes with the look |
