---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1920x1080
look: paper
captions: off
color-ground: "#E9DFC9"
color-ink: "#22252B"
color-ai: "#C26A00"
color-alone: "#1F5FBF"
color-quiet: "#6F6C66"
color-paper: "#FFFFFF"
color-sun: "#E9B44C"
---

# Example

## Look

Cut paper on a kitchen table, moved by hand in small steps.

## Beat 1: The house rule

- transition_in: cut
- background: ground
- voiceover: "Then try one house rule. Your turn first. Before opening the chatbot,"
- scene: A card with the rule lands, then a closed laptop
- focus: the rule
- done: card, child on a yellow disc, closed laptop

| layer | kind | content | box | style |
|---|---|---|---|---|
| sun | circle | yellow disc | 56 6 40 71 | fill=sun |
| kid | image | img_kid_talk.svg | 60 22 34 66 |  |
| card | rect | card | 6 14 50 46 | fill=paper; radius=1 |
| tag | text | House rule | 12 20 38 9 | size=4.5; fill=quiet |
| rule | text | Your turn<br>first | 10 30 42 26 | size=10; fill=alone; font=display; weight=900 |
| laptop | image | img_laptop_closed.svg | 10 66 40 26 |  |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | card | drop-in 0.5s | sfx_paper_slide.mp3 |
| "house" | | tag | fade-in | - |
| "Your" | | rule | speak-in | - |
| "chatbot" | | laptop | slide-in-left 0.5s | sfx_paper_slide.mp3 |

## Beat 2: An attempt

- transition_in: push-left
- background: ground
- voiceover: "they write down an attempt, even a wrong one."
- scene: A sheet with a crossed-out line; the camera moves in
- focus: the crossed-out line
- done: sheet on blue, camera nearer the mistake

| layer | kind | content | box | style |
|---|---|---|---|---|
| blue | rect | blue sheet | 8 10 44 80 | fill=alone; radius=1 |
| sheet | image | img_attempt.svg | 13 13 34 74 |  |
| say | text | Wrong is fine | 56 30 38 26 | size=11; fill=ink; font=display; weight=900 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "write" | | sheet | drop-in 0.5s | sfx_paper_slide.mp3 |
| "even" | | say | rise-in | - |
| "wrong" | | frame | view-to 0.8s box=9 8 88 88 | - |

## Beat 3: The prompt

- transition_in: push-left
- background: ground
- voiceover: "And when they do open it, have them start with something like this. "Don't give me the answer. Ask me what I've tried, then give me one hint.""
- scene: A chat window in which the child writes the prompt
- focus: the messages
- done: three messages in the window, child beside it

| layer | kind | content | box | style |
|---|---|---|---|---|
| sky | rect | yellow sheet | 4 10 34 60 | fill=sun; radius=1 |
| kid | image | img_kid_front.svg | 4 26 34 66 |  |
| head | text | Start like this | 42 7 52 12 | size=7; fill=ink; font=display; weight=900 |
| chat | chat | me: Don't give me the answer.; me: Ask me what I've tried,; me: then give me one hint. | 42 22 52 68 | size=5.2; fill=ai |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "open it" | | chat | drop-in 0.5s | sfx_paper_slide.mp3 |
| "start" | | head | rise-in | - |
| "Don't" | | chat | add 0.35s item=1 | sfx_tap.mp3 vol=0.2 |
| "Ask" | | chat | add 0.35s item=2 | sfx_tap.mp3 vol=0.2 |
| "then" | | chat | add 0.35s item=3 | sfx_tap.mp3 vol=0.2 |

## Assets

| file | what | how |
|---|---|---|
| img_kid_talk.svg | Child | draw |
| img_kid_front.svg | Child from the front | draw |
| img_laptop_closed.svg | Laptop | draw |
| img_attempt.svg | Attempt | draw |
| sfx_paper_slide.mp3 | paper slide | sfx: comes with the look |
| sfx_tap.mp3 | tap | sfx: comes with the look |
