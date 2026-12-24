# Publish

Everything the user pastes into YouTube, in one file: `youtube_seo.md` in the video's folder. No setup is needed. YouTube's limits and settings were checked against YouTube Help in December 2026.

1. **Read what the video really says:** `production/final.srt` if the film is done, else `youtube_script.md` or a transcript. A title is judged by whether the video keeps it.
2. **Write `youtube_seo.md`** in the layout below, in the language of the viewers. Follow the user's own upload template if they have one. An earlier file is never written over: save `youtube_seo_v2.md`. If they want only titles or only a description, give that.
3. **Check it:** `uv run SKILL/scripts/check_script.py VIDEO/youtube_seo.md` finds chapters YouTube would ignore and a description that is too long.
4. **Hand over:** the path, your pick with its reason, and what is still an estimate. Say that scores compare titles and predict nothing. Then offer the thumbnail flow, which reads the picked title and the concepts from this file.

Contents: Titles · Thumbnail concepts · Description, chapters, tags · Upload settings · Layout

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

An example, for a Short that shows why an average salary misleads: "Nobody Here Earns the Average Salary" scores Gap 2, Stakes 1, Fit 1, Payoff 2, Glance 2: 8. "Mean vs Median Explained" scores 0, 0, 2, 2, 2: 6. It is clear and searchable but gives no reason to click, so its words go in the description instead.

## Thumbnail concepts

Title and picture are one pitch, so note two or three concepts beside the titles; the thumbnail flow lays them out and makes them. "Finding a concept" in `references/thumbnail_concepts.md` says where good ones come from. They differ in idea, not in colour, and carry at most 4 words that add to the title: the title says "This SQL Query Doubled Our Revenue", the picture says "$750?" beside a small "$350". If the thumbnails exist already, write down which title each goes with instead.

## Description, chapters, tags

- **Description:** the first two lines show before "more", so say what the viewer will be able to do, using the 1-2 main phrases from the title naturally. Then a short summary, chapters, links the user gave, and sources for claims. The limit is 5,000 characters; 100-200 words usually do.
- **Chapters:** start at 0:00, at least three, in ascending order, each 10 seconds or longer, or YouTube ignores them. Name them so the list reads as a story without giving away the twist. Take the times from the finished film: `production/final.srt` says when each line is spoken. Without a film, take those `check_script.py` prints for the script, and tell the user they are estimates to replace after the edit. Skip chapters for Shorts.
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

## Layout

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

<only without a finished film: Chapter times are estimates. Replace them after the edit.>

## Tags

```text
<comma-separated>
```

## Hashtags

## Pinned comment

## Upload settings
````
