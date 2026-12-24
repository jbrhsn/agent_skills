---
title: Example
type: faceless explainer
fps: 30
voiceover: ../voiceover/voiceover.wav
music: none
stage: sample
format: 1920x1080
look: whiteboard
color-ground: "#FDFDFB"
color-ink: "#22252B"
color-ai: "#C26A00"
color-alone: "#1F5FBF"
color-quiet: "#6F6C66"
color-paper: "#FFFFFF"
---

# Example

## Look

Marker on a white board. Black lines, amber for AI, blue for work done alone.

## Beat 1: The lesson

- transition_in: cut
- background: ground
- voiceover: "First, the teacher explained the topic. Then came practice."
- scene: A teacher points at a board, an arrow leads to practice
- focus: the pen writing
- done: board with Lesson, an arrow, and Practice

| layer | kind | content | box | style |
|---|---|---|---|---|
| board | rect | the board | 34 14 28 34 | fill=paper; stroke=ink; radius=1 |
| lesson | text | Lesson | 36 20 24 20 | size=9; fill=ink; font=display |
| teacher | figure | stand calm | 6 22 26 62 |  |
| to | arrow | from lesson to practice | 64 34 14 26 | dir=down-right; bend=25 |
| practice | text | Practice | 66 62 28 16 | size=9; fill=alone; font=display |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | +-0.01s (65.23s) | board | draw-in 0.7s | sfx_marker.mp3 fit vol=0.2 |
| "teacher" | | teacher | pose-to 0.4s pose=point happy | - |
| "explained" | | lesson | wipe-in 0.5s | sfx_marker.mp3 fit vol=0.2 |
| "topic" | | to | draw-in 0.5s | sfx_marker.mp3 fit vol=0.2 |
| "came" | | practice | wipe-in 0.6s | sfx_marker.mp3 fit vol=0.2 |

## Beat 2: Two groups

- transition_in: wipe-left
- background: ground
- voiceover: "One group had only their books and notes. Another had a basic chatbot, a lot like ChatGPT."
- scene: Two students, one gets books, the other a laptop
- focus: the two students
- done: books on the left, laptop on the right, a student beside each

| layer | kind | content | box | style |
|---|---|---|---|---|
| a | figure | stand calm | 6 32 20 50 |  |
| b | figure | stand calm | 30 32 20 50 |  |
| books | image | img_books_notes.svg | 26 40 20 30 |  |
| books-label | text | Books and notes | 22 74 28 10 | size=5.5; fill=quiet |
| laptop | image | img_laptop_open.svg | 74 38 21 32 |  |
| laptop-label | text | Basic chatbot | 70 74 25 10 | size=5.5; fill=ai |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | b | walk-to 1.4s box=52 32 20 50 | - |
| "books" | | books | draw-in 0.4s | sfx_marker.mp3 fit vol=0.2 |
| "notes" | | books-label | wipe-in 0.4s | sfx_marker.mp3 fit vol=0.2 |
| "Another" | | laptop | draw-in 0.8s | sfx_marker.mp3 fit vol=0.2 |
| "chatbot" | | laptop-label | wipe-in 0.4s | sfx_marker.mp3 fit vol=0.2 |
| "a lot" | | b | pose-to pose=cheer happy | - |

## Beat 3: The test

- transition_in: carry
- background: ground
- voiceover: "After that, everything was put away, and everyone took a test alone."
- scene: Books and laptop leave, the students face a test
- focus: the test between them
- done: only two worried students and the test sheet

| layer | kind | content | box | style |
|---|---|---|---|---|
| a | same | 2.a |  |  |
| b | same | 2.b |  |  |
| books | same | 2.books |  |  |
| books-label | same | 2.books-label |  |  |
| laptop | same | 2.laptop |  |  |
| laptop-label | same | 2.laptop-label |  |  |
| sheet | image | img_worksheet.svg | 28 30 22 44 |  |
| test | text | Test, alone | 24 76 30 11 | size=6.5; fill=alone |

| at | time | layer | move | sound |
|---|---|---|---|---|
| "everything" | | books | slide-out-left 0.4s | sfx_slide_away.mp3 |
| "everything" | | books-label | fade-out | - |
| "put away" | | laptop | slide-out-right 0.4s | - |
| "put away" | | laptop-label | fade-out | - |
| "everyone" | | a | pose-to pose=think worried | - |
| "everyone" | | b | pose-to pose=slump worried | - |
| "was put away" | | sheet | draw-in 1s | sfx_marker.mp3 fit vol=0.2 |
| "took" | | test | wipe-in 0.5s | sfx_marker.mp3 fit vol=0.2 |

## Assets

| file | what | how |
|---|---|---|
| img_books_notes.svg | Books | draw |
| img_laptop_open.svg | Laptop | draw |
| img_worksheet.svg | Worksheet | draw |
| sfx_marker.mp3 | marker | sfx: comes with the look |
| sfx_slide_away.mp3 | slide away | sfx: comes with the look |
