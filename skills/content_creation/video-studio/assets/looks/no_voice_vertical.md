---
title: Example without a voice
type: wordless short
fps: 30
voiceover: none
music: music_example.mp3
format: 1080x1920
look: line
max-still: 3
font-display: JetBrains Mono
font-body: JetBrains Mono
color-ground: "#020101"
color-ink: "#D6D6D6"
color-object: "#958979"
color-shade: "#575656"
color-warm: "#E0A060"
---

# One Plate

## Look

Two stages in the dark, pale figures, one lamp. No voice: one plate lands on every beat (0.6s), the counter jumps on the drop at 9.8s.

## Beat 1: Same plate

- transition_in: cut
- background: ground
- voiceover: none
- hold: until music 5.0s
- scene: Two stages with the same sink and plate; above it is washed at once
- focus: the upper plate leaving
- done: the upper sink is empty, the lower one holds one plate

| layer | kind | content | box | style |
|---|---|---|---|---|
| lamp1 | circle | lamp | 47 19 6 1.2 | fill=warm |
| floor1 | line | ground line above | 0 44 100 0.25 | fill=shade |
| sink1 | rect | sink above | 55 38 26 6 | fill=object; radius=0.6 |
| now | text | NOW | 36 14 28 3.4 | size=2.6; fill=ink; font=display |
| kid1 | figure | hold happy | 22 27 26 17 | stroke=ink; fill=ground |
| clean | rect | plate above | 58 37.2 20 0.8 | fill=ink; radius=0.4 |
| floor2 | line | ground line below | 0 76 100 0.25 | fill=shade |
| sink2 | rect | sink below | 55 70 26 6 | fill=object; radius=0.6 |
| later | text | LATER | 36 76.6 28 3.4 | size=2.6; fill=ink; font=display |
| kid2 | figure | stand calm | 22 59 26 17 | stroke=ink; fill=ground |
| p1 | rect | plate 1 | 58 69.2 20 0.8 | fill=ink; radius=0.4 |
| day | text | DAY 1 | 30 46 40 6 | size=4.4; fill=ink; font=display; weight=700 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start +0.6s | | day | pulse | - |
| music 2.6s | | clean | slide-out-right 0.4s | sfx_slide_away.mp3 vol=0.3 |
| music 2.6s | | kid1 | pose-to pose=cheer happy | - |
| start +3.8s | | kid2 | pose-to pose=shrug calm | - |

## Beat 2: It piles up

- transition_in: carry
- background: ground
- voiceover: none
- hold: until music 9.8s
- scene: One more plate lands below on every beat of the music
- focus: the growing pile
- done: eight plates lie in the lower sink

| layer | kind | content | box | style |
|---|---|---|---|---|
| lamp1 | same | 1.lamp1 |  |  |
| floor1 | same | 1.floor1 |  |  |
| sink1 | same | 1.sink1 |  |  |
| now | same | 1.now |  |  |
| kid1 | same | 1.kid1 |  |  |
| floor2 | same | 1.floor2 |  |  |
| sink2 | same | 1.sink2 |  |  |
| later | same | 1.later |  |  |
| kid2 | same | 1.kid2 |  |  |
| p1 | same | 1.p1 |  |  |
| day | same | 1.day |  |  |
| p2 | rect | plate 2 | 58.8 68.15 20 0.8 | fill=ink; radius=0.4 |
| p3 | rect | plate 3 | 57.2 67.1 20 0.8 | fill=ink; radius=0.4 |
| p4 | rect | plate 4 | 58 66.05 20 0.8 | fill=ink; radius=0.4 |
| p5 | rect | plate 5 | 58.8 65 20 0.8 | fill=ink; radius=0.4 |
| p6 | rect | plate 6 | 57.2 63.95 20 0.8 | fill=ink; radius=0.4 |
| p7 | rect | plate 7 | 58 62.9 20 0.8 | fill=ink; radius=0.4 |
| p8 | rect | plate 8 | 58.8 61.85 20 0.8 | fill=ink; radius=0.4 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | day | text-to text="DAY 8" | - |
| music 5.0s | | p2 | drop-in 0.25s | sfx_tap.mp3 vol=0.3 |
| music 5.6s | | p3 | drop-in 0.25s | - |
| music 6.2s | | p4 | drop-in 0.25s | sfx_thud_soft.mp3 vol=0.25 |
| music 6.8s | | p5 | drop-in 0.25s | - |
| music 7.4s | | p6 | drop-in 0.25s | sfx_tap.mp3 vol=0.3 |
| music 8.0s | | p7 | drop-in 0.25s | - |
| music 8.6s | | p8 | drop-in 0.25s | sfx_thud_soft.mp3 vol=0.25 |

## Beat 3: The tower

- transition_in: carry
- background: ground
- voiceover: none
- hold: until music 14.6s
- scene: On the drop the counter jumps and the pile becomes a tower
- focus: the tower reaching the band
- done: sixteen plates reach almost to the counter

| layer | kind | content | box | style |
|---|---|---|---|---|
| lamp1 | same | 2.lamp1 |  |  |
| floor1 | same | 2.floor1 |  |  |
| sink1 | same | 2.sink1 |  |  |
| now | same | 2.now |  |  |
| kid1 | same | 2.kid1 |  |  |
| floor2 | same | 2.floor2 |  |  |
| sink2 | same | 2.sink2 |  |  |
| later | same | 2.later |  |  |
| kid2 | same | 2.kid2 |  |  |
| p1 | same | 2.p1 |  |  |
| day | same | 2.day |  |  |
| p2 | same | 2.p2 |  |  |
| p3 | same | 2.p3 |  |  |
| p4 | same | 2.p4 |  |  |
| p5 | same | 2.p5 |  |  |
| p6 | same | 2.p6 |  |  |
| p7 | same | 2.p7 |  |  |
| p8 | same | 2.p8 |  |  |
| p9 | rect | plate 9 | 57.2 60.8 20 0.8 | fill=ink; radius=0.4 |
| p10 | rect | plate 10 | 58 59.75 20 0.8 | fill=ink; radius=0.4 |
| p11 | rect | plate 11 | 58.8 58.7 20 0.8 | fill=ink; radius=0.4 |
| p12 | rect | plate 12 | 57.2 57.65 20 0.8 | fill=ink; radius=0.4 |
| p13 | rect | plate 13 | 58 56.6 20 0.8 | fill=ink; radius=0.4 |
| p14 | rect | plate 14 | 58.8 55.55 20 0.8 | fill=ink; radius=0.4 |
| p15 | rect | plate 15 | 57.2 54.5 20 0.8 | fill=ink; radius=0.4 |
| p16 | rect | plate 16 | 58 53.45 20 0.8 | fill=ink; radius=0.4 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| music 9.8s | | day | text-to text="DAY 30" | sfx_thud_soft.mp3 vol=0.5 |
| music 9.8s | | kid2 | pose-to pose=slump worried | - |
| music 9.8s | | p9 | drop-in 0.2s | - |
| music 10.4s | | p10 | drop-in 0.2s | sfx_tap.mp3 vol=0.3 |
| music 11.0s | | p11 | drop-in 0.2s | - |
| music 11.6s | | p12 | drop-in 0.2s | sfx_thud_soft.mp3 vol=0.25 |
| music 12.2s | | p13 | drop-in 0.2s | - |
| music 12.8s | | p14 | drop-in 0.2s | sfx_tap.mp3 vol=0.3 |
| music 13.4s | | p15 | drop-in 0.2s | - |
| music 14.0s | | p16 | drop-in 0.2s | sfx_thud_soft.mp3 vol=0.25 |

## Beat 4: The point

- transition_in: carry
- background: ground
- voiceover: none
- hold: 3s
- scene: The saying takes the counter's place
- focus: the saying
- done: both lines readable, the tower still there

| layer | kind | content | box | style |
|---|---|---|---|---|
| floor2 | same | 3.floor2 |  |  |
| sink2 | same | 3.sink2 |  |  |
| later | same | 3.later |  |  |
| kid2 | same | 3.kid2 |  |  |
| floor1 | same | 3.floor1 |  |  |
| sink1 | same | 3.sink1 |  |  |
| lamp1 | same | 3.lamp1 |  |  |
| kid1 | same | 3.kid1 |  |  |
| p1 | same | 3.p1 |  |  |
| p2 | same | 3.p2 |  |  |
| p3 | same | 3.p3 |  |  |
| p4 | same | 3.p4 |  |  |
| p5 | same | 3.p5 |  |  |
| p6 | same | 3.p6 |  |  |
| p7 | same | 3.p7 |  |  |
| p8 | same | 3.p8 |  |  |
| p9 | same | 3.p9 |  |  |
| p10 | same | 3.p10 |  |  |
| p11 | same | 3.p11 |  |  |
| p12 | same | 3.p12 |  |  |
| p13 | same | 3.p13 |  |  |
| p14 | same | 3.p14 |  |  |
| p15 | same | 3.p15 |  |  |
| p16 | same | 3.p16 |  |  |
| say | text | ONE PLATE.<br>EVERY DAY. | 12 46 76 7 | size=2.8; fill=ink; font=display; weight=700 |

| at | time | layer | move | sound |
|---|---|---|---|---|
| start | | say | words-in 0.8s | - |
| music 17.0s | | say | dim | - |

## Assets

| file | what | how |
|---|---|---|
| music_example.mp3 | 100 beats a minute, quiet until 9.0s, drop at 9.8s, ends at 17s | user: slow build with one clear drop |
| sfx_tap.mp3 | plate lands | sfx: tap |
| sfx_thud_soft.mp3 | drop | sfx: thud |
| sfx_slide_away.mp3 | plate slides | sfx: slide |
