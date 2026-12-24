# Cutting

`cut.md` has settings and two tables. Words are the numbers from `words`.

```markdown
---
format: 1920x1080
fps: 30
pause: 0.35
focus: 50 20
---

## Keep

| file | words | zoom | why |
|---|---|---|---|
| f2 | 1-8 | 1 | hello, and what this is |
| f2 | 18-32, 35-49 | 1.1 | what is being built |
| f1 | 3.2s-8.5s | 1 | in seconds; words whose middle lies in it count as kept |

## Removed

| file | words | why |
|---|---|---|
| f2 | 9-17 | side remark |
```

Rows are played in this order, so moving a row moves the passage. `format`: 1920x1080, 1080x1920 or 1080x1080. `focus` is the point (x y in %) that stays when the shape does not fit; put it on the eyes, judged from `footage.jpg`; it does nothing when footage and frame have the same shape.

## What goes

1. **Mistakes:** a sentence that is started again (keep the last complete one, not the first), slips, coughs, talk to somebody in the room.
2. **Filler:** um, "so yeah", "you know", a word said twice. Leave one if it carries the feeling of the sentence.
3. **Detours** that do not serve the film's message, and sentences that contradict each other. Name these to the user: that is their content.
4. **Pauses:** `pause` cuts them down by itself. 0.35 s suits an explainer, 0.2 a short, 0.6 a calm story. Keep a longer one after an important line by raising it.

What stays must still be what the person meant. Never join words into a claim they did not make. Everything removed gets a row and an honest reason; the user sees that table.

## Where to cut

- At pauses. A cut inside flowing speech damages a word on one side. If `CHECK` reports one, drop or keep a few words more until both ends lie in a pause.
- No pause there at all? Then keep the sentence up to its real pause, even with a few words you would rather lose. The same for a word that runs into the next one ("yeah, because").
- Word times near a pause can be wrong: a word may be listed before the pause and spoken after it. `words` listens after each pause and moves such words ("put behind the pause"). If the user misses a word in a clip, look there first.
- **An enumeration or half a sentence** that is cut off ("a video editor or a videographer, |") needs its own pause after it, `+0.6s`, or it sounds broken.
- **`pause` as a column** in the Keep table sets it for one row; `1` leaves pauses up to a second alone. Empty cells use the setting at the top. Cutting 0.1 s out of a pause gains nothing and costs a joint.
- **Breath:** `1-17 +0.3s` leaves that much more silence after a row, if it is there. Use it after the opening sentence, before a new thought and after the strongest line.
- **`only 0.00s of silence follow`:** the pause is shorter than the breath you asked for. Take the `+` off, or end the row at a longer pause.
- `cut` prints the time in the film before every line; name these times to the user.
- `cut` listens to its result again and reports words that no longer sound whole. If a cut lies in a pause and it still hears another word, the transcript may be wrong there: a question for the user, not a reason to move the cut. It catches much, not everything: ask the user to listen at the places it names.
- **A left-out sound** is reported with "THERE IS A VOICE IN IT" or without. With a voice it may be a word that was not understood: ask the user what is said there. Without, it is a breath, a noise or a whispered end of a word. This is measured, not heard; never tell the user "it is only breath".
- **"is still sounding, until about 99.02s"**: the row cuts its last word off. Use the end it names.
- Two takes of a sentence: compare the ends. The better one is usually the later one.
- **A gesture right after the last word** (a hand to the mouth) is no reason to shorten the word. End the row where the sound has died away plus about 0.3 s, and hide the gesture in the storyboard: change to a full-frame graphic on the last word. A row in seconds (`94.14s-99.26s`) sets such an end exactly.

## Hiding the joints

A cut within one shot is a jump. Change the size between neighbouring rows: `zoom` 1, then 1.1 or 1.12, never two joints in a row with the same zoom. Go closer on what matters, back out on a new thought. Above 1.25 the picture gets soft. The other way is to cover the joint with a graphic or recording; then the zoom may stay.

## Sound recorded separately

`sort` recognises a separate recording of the same speech and lines it up; the cut then uses it instead of the camera's sound.
