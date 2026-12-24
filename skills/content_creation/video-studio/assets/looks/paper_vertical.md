---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1080x1920
look: paper
captions: on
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
| sun | circle | yellow disc | 16 34 80 45 | fill=sun |
| kid | image | img_kid_talk.svg | 34 30 56 32 |  |
| card | rect | card | 7 9 80 21 | fill=paper; radius=1 |
| tag | text | House rule | 12 11 70 4 | size=2.6; fill=quiet |
| rule | text | Your turn<br>first | 12 15.5 70 13 | size=5.4; fill=alone; font=display; weight=900 |
| laptop | image | img_laptop_closed.svg | 6 52 40 11 |  |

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
| blue | rect | blue sheet | 12 10 72 40 | fill=alone; radius=1 |
| sheet | image | img_attempt.svg | 18 12 60 36 |  |
| say | text | Wrong is fine | 10 52 76 9 | size=5.4; fill=ink; font=display; weight=900 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "write" | | sheet | drop-in 0.5s | sfx_paper_slide.mp3 |
| "even" | | say | rise-in | - |
| "wrong" | | frame | view-to 0.8s box=6 6 88 88 | - |

## Beat 3: The prompt

- transition_in: push-left
- background: ground
- voiceover: "And when they do open it, have them start with something like this. "Don't give me the answer. Ask me what I've tried, then give me one hint.""
- scene: A chat window in which the child writes the prompt
- focus: the messages
- done: three messages in the window, child beside it

| layer | kind | content | box | style |
|---|---|---|---|---|
| sky | rect | yellow sheet | 20 45 60 30 | fill=sun; radius=1 |
| kid | image | img_kid_front.svg | 28 46 48 18 |  |
| head | text | Start like this | 8 8 80 7 | size=4.6; fill=ink; font=display; weight=900 |
| chat | chat | me: Don't give me the answer.; me: Ask me what I've tried,; me: then give me one hint. | 7 16 82 28 | size=2.2; fill=ai |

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
