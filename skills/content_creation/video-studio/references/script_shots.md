# The shot list, `youtube_visuals.md`

For a film the user shoots or edits by hand. When the film is rendered here, write a storyboard instead: it holds the same decisions in a form the scripts can build. Follow the user's own shot list or template if they have one.

Contents: Visual direction · Elements · Placement · Visuals layout · Check · One idea in two files

## Visual direction

An editor who never spoke to the user should be able to make the video from this file. "Show something about databases" fails that test. "The orders table, 3 rows, centred; Ana's row turns amber, then splits into three" passes.

- **Show the subject, not a mood.** A stock clip of someone typing explains nothing. One row splitting into three explains the whole idea.
- **Change the picture when the idea changes,** not every two seconds. People need time to read code, so hold it and move a highlight instead.
- **Say it and show it together.** The visual lands on the word, not after it.
- **Plant an image, then bring it back changed.** Show the thing at the centre of the story early (the green tick, the full bin), and frame it the same way at the turn or the close. The viewer sees the change before the voice explains it.
- **Give the biggest moment silence.** Mark a hold of one or two seconds after the main surprise.
- **Match the type.** Faceless has no talking head and no presenter in any beat; use diagrams, screen recordings, and text in those places. On camera, the face carries the hook, mistakes, and opinions. For a mix, say at each beat which one is full frame.
- **Ask only for what the user can make.** Don't direct footage of events that may not have been filmed; offer a diagram or a recreation labelled as one.

## Elements

| Element | Use it for | Specify |
|---|---|---|
| Talking head (not faceless) | Hook, opinion, mistake, close | Framing, side of the frame, expression or gesture |
| Screen recording | Demos and proof | App, exact state, what is clicked or typed, zoom target, speed |
| Code or terminal | The one line that matters | Lines shown, highlighted line, font large enough for a phone |
| Diagram or animation | Cause, flow, comparison | Shapes, labels, start state, what moves, end state |
| Text overlay | Key number, term, exception | Exact words (about 6 or fewer), position, when it leaves |
| Chart | Results | Type, axes, values, source line |
| Picture in picture (not faceless) | A reaction during a demo | Corner and size, clear of the content |
| B-roll or stock | A real place or object | The exact shot, and why a diagram won't do |
| Sound | A reveal, or a drop to silence | One effect and its moment; keep music low under speech |

On-screen text adds to the voice: the exact figure when the voice rounds, a label, a short exception ("Secret keys only"). Repeating the narration makes people read and listen to the same thing. Captions are a separate track.

## Placement

Name positions plainly: full frame, left or right half, upper third, lower third, a corner. For 16:9, keep the bottom edge free for captions and the progress bar, and leave space in the last 5-20 seconds for the end screen. For Shorts (9:16), keep text in the middle: the app covers the bottom and the right edge. Many people watch muted, so put the subject on screen in the first frame.

## Visuals layout

Times come from `check_script.py` and are estimates; say so once at the top. One beat covers a sentence to a short paragraph. The beats together cover the whole script, in order.

````markdown
# Visual direction: <working title>

**Type:** <on camera | faceless | camera and screen> · <16:9 | 9:16> · about <runtime>, estimated at 150 words a minute, before pauses and demos

**Look:** <background, 2-3 colours and what each means, font style, pace>

## Prepare first

- **Record:** <camera shots; screen recordings, with the starting state>
- **Make:** <diagrams, charts, overlays>
- **Demo material:** <code, queries, or data in a code block, complete enough to run>

## Voice notes

- <pronunciations, words to stress, where the tone turns>

## Beats

### 1 · 0:00 · <what this beat does: hook, proof, turn>

- **Voice:** "<first few words> ... <last few words>"
- **Main visual:** <element>: <what is seen, where, and how it changes>
- **Text overlay:** "<exact words>", <position>, <when>
- **Sound and cut:** <effect, hold, or transition>
````

Copy the Voice words exactly from the script, because `check_script.py` matches them. Write `**Voice:** (silent)` for a beat with no speech. Drop lines a beat doesn't need.

## Check

```bash
uv run SKILL/scripts/check_script.py VIDEO/youtube_visuals.md
```

It finds spoken lines with no picture. Both files carry the same version ending (`_v2`); when the script changes, change this one too.

## One idea in two files

A faceless Short, to show what goes where. The salaries are a plain teaching example.

**Script, in full:**

```text
The average salary at this company is a hundred and forty-five thousand dollars. Nobody here earns that.

Ten people. Nine of them earn fifty thousand. The founder earns a million.

Add it up, divide by ten. A hundred and forty-five thousand. The maths is right. The picture is wrong.

Now line everyone up and look at the middle. Fifty thousand. That's the median.

So next time someone quotes an average, ask for the median.
```

**Visuals, one beat of five:**

```markdown
### 2 · 0:06 · Proof

- **Voice:** "Ten people. Nine of ... earns a million."
- **Main visual:** Diagram: ten person icons in one row across the middle. Nine turn grey with "$50K" beneath. On "founder", the tenth grows to double height and turns amber.
- **Text overlay:** "$1M" above the tenth icon, on "million", stays
- **Sound and cut:** One low thud on "million", then hold one second
```

Why it works: the voice says "a million" and the screen shows "$1M", so neither repeats the other in full. The overlay sits on the thing it labels. The script holds no trace of any of it.
