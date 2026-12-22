# YouTube Visuals and SEO

How to write `youtube_visuals.md` and `youtube_seo.md` from a finished script. The layouts are starting points; follow the user's own shot list or upload template if they have one. YouTube's limits and settings were checked against YouTube Help in December 2026.

Contents: Visual direction · Elements · Placement · Visuals layout · Titles · Thumbnail · Description, chapters, tags · Upload settings · SEO layout · One idea in three files

## Visual direction

An editor who never spoke to the user should be able to build the video from this file. "Show something about databases" fails that test. "The orders table, 3 rows, centred; Ana's row turns amber, then splits into three" passes.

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

Times come from `check_output.py` and are estimates; say so once at the top. One beat covers a sentence to a short paragraph. The beats together cover the whole script, in order.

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

Copy the Voice words exactly from the script, because the check script matches them. Write `**Voice:** (silent)` for a beat with no speech. Drop lines a beat doesn't need.

## Titles

Title and thumbnail are one pitch, so design them together. A good title leaves a specific gap: too vague and nobody knows why to care, too complete and there is no reason to click.

| Too vague | Too complete | Specific gap |
|---|---|---|
| This SQL Mistake Is Huge | How a One-to-Many JOIN Inflates SUM | This SQL Query Doubled Our Revenue (On Paper) |
| Stop Doing This in Your App | Don't Put Secret Keys in Frontend Code | Your .env File Isn't Hiding That Key |

Draft about ten from different angles (result, mistake, mystery, contrast, plain search phrase) and show the best five, rated. Rate the user's own title in the same table, and use it if they want it.

**Rating.** Give 0, 1, or 2 for each, and add them for a score out of 10:

| Trait | A 2 looks like |
|---|---|
| Gap | A specific question the viewer now wants answered |
| Stakes | It touches something they could lose, gain, or be wrong about |
| Fit | The viewer would think "that's me", in words they would use or search |
| Payoff | The script fully delivers it. A 0 here means a misleading title, so don't recommend it |
| Glance | Clear on a phone in one look; the key words come first, about 60 characters or fewer (YouTube's limit is 100) |

The score compares titles with each other on traits that tend to earn clicks and shares. It doesn't predict views, and the file says so. Spread the scores: five titles at 9 tell the user nothing.

## Thumbnail

Give two or three concepts that differ in idea, not colour. For each: one subject, where it sits, at most 4 words of text, the colours, and the feeling. The text adds to the title and never repeats it: the title says "This SQL Query Doubled Our Revenue", the thumbnail says "$750?" beside a small "$350". It has to read at the size of a postage stamp. Keep the bottom-right corner clear for the runtime badge. The strongest concept often freezes a story: the instant before or after it goes wrong, with one clue that makes people ask what happened. Offer one like that when the video has such a moment. A face helps only if it shows a real reaction, and a faceless channel uses an object, a number, or a before and after.

Size: 3840×2160 for videos, 2160×3840 for Shorts, JPG or PNG. If the user wants AI image prompts, use the prompt template in `images.md` with this format and save them in `image_prompts.md`.

## Description, chapters, tags

- **Description:** the first two lines show before "more", so say what the viewer will be able to do, using the 1-2 main phrases from the title naturally. Then a short summary, chapters, links the user gave, and sources for claims. The limit is 5,000 characters; 100-200 words usually do.
- **Chapters:** start at 0:00, at least three, in ascending order, each 10 seconds or longer, or YouTube ignores them. Name them so the list reads as a story without giving away the twist. Times are estimates until the edit is done, so tell the user to replace them. Skip chapters for Shorts.
- **Tags:** YouTube says they play a minimal role, so 5-8 are plenty: the topic, close variants, common misspellings. Never put a tag list in the description; YouTube treats that as spam.
- **Hashtags:** up to three show by the title. Use 0-3 specific ones.
- **Pinned comment:** one question that is easy to answer, or the promised resource.

## Upload settings

Include only the lines that apply:

- **A/B test:** up to 3 titles or thumbnails, on desktop, long videos only. Watch time picks the winner, not clicks. Suggest which to test and what the test would teach.
- **AI use:** disclose realistic altered or synthetic scenes, or a real person shown saying or doing what they didn't. AI help with the script, title, or thumbnail, or cloning your own voice, needs no disclosure.
- **Paid promotion:** tick the box if there is any.
- **Shorts:** links in the description and comments aren't clickable, so set a related video.
- **End screen and playlist:** the next video the script points to.
- **After about two days:** look at retention at 30 seconds against the user's own recent videos. An early drop means the opening didn't match the title; a dip at a seam means it felt like an ending.

## SEO layout

````markdown
# YouTube SEO: <working title>

## Titles

Scores compare these titles on traits that tend to earn clicks. They don't predict views.

| # | Title | Gap | Stakes | Fit | Payoff | Glance | Score |
|---|---|---|---|---|---|---|---|

**Pick:** <title>, because <reason>. **Test against:** <title>, to learn <what>.

## Thumbnail concepts

### A. <name> (recommended)

<subject and position; text; colours; feeling; which titles it pairs with>

## Description

```text
<ready to paste, chapters included>
```

Chapter times are estimates. Replace them after the edit.

## Tags

```text
<comma-separated>
```

## Hashtags

## Pinned comment

## Upload settings
````

## One idea in three files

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

**Titles:** "Nobody Here Earns the Average Salary" scores Gap 2, Stakes 1, Fit 1, Payoff 2, Glance 2: 8. "Mean vs Median Explained" scores 0, 0, 2, 2, 2: 6. It is clear and searchable but gives no reason to click, so its words go in the description instead.

Why it works: the voice says "a million" and the screen shows "$1M", so neither repeats the other in full. The overlay sits on the thing it labels. The script holds no trace of any of it.
