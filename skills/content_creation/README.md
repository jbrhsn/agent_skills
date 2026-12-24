# Content Creation Skills

<p align="center">
  <img src="../../assets/readme/hero-content.svg" alt="Your draft, ready to publish as an article, a post or a video" width="100%">
</p>

Skills that turn a draft into platform-native posts for professional audiences, mine rough notes into ideas for new drafts, and make videos on your own computer, from the topic and script to the finished film.

<p align="center">
  <a href="content-crafter/README.md"><img src="../../assets/readme/card-content-crafter.svg" alt="content-crafter: Adapts your draft for LinkedIn, Medium or X, in your own voice." width="49%"></a>
  <a href="video-studio/README.md"><img src="../../assets/readme/card-video-studio.svg" alt="video-studio: Makes videos on your computer, from idea and script to film, Shorts and thumbnail." width="49%"></a>
</p>

| Skill | Use for | Typical output |
|---|---|---|
| [content-crafter](content-crafter/README.md) | Adapting a `draft.md` into a LinkedIn post, Medium article, or a set of X posts in the author's voice, told as a story where that helps; rating and rewriting a post for virality; mining rough notes into post ideas | `linkedin_post.md`, `medium_article.md` with `medium_notes.md`, or `x_posts.md`, next to the draft, with unsupported claims and gaps reported in chat; for mining, one folder per idea with a `draft.md` scaffold |
| [video-studio](video-studio/README.md) | Any step of a video: finding a topic, script, voiceover or your cloned voice, transcript, sound effects, storyboard, rendering, editing raw footage, cutting Shorts, titles and description, thumbnail | One folder per video with `youtube_script.md`, `voiceover/`, `storyboard/`, `production/final.mp4`, `youtube_seo.md` and `thumbnail/` |

## Installation

Preview or sync using the repository sync scripts:

```bash
uv run scripts/sync_all.py --dry-run
uv run scripts/sync_all.py
```

The skills operate directly in the user's workspace. `video-studio` downloads its tools and models into `assets/` at the root of that repo; its README lists the sizes. Bundled reference guides and templates resolve relative to the skill directory; the author's voice profile, `voice.md`, lives in `content-creation/` when the project has that folder, else in the project root.

