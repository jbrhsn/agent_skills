# Content Creation Skills

<p align="center">
  <img src="../../assets/readme/hero-content.svg" alt="Your draft, ready to publish as an article, a post or a video" width="100%">
</p>

Skills that turn a finished draft into platform-native posts and YouTube videos for professional audiences, and mine rough notes into ideas for new drafts.

<p align="center">
  <a href="content-crafter/README.md"><img src="../../assets/readme/card-content-crafter.svg" alt="content-crafter: Adapts your draft for LinkedIn, Medium, X or YouTube, in your own voice." width="49%"></a>
</p>

| Skill | Use for | Typical output |
|---|---|---|
| [content-crafter](content-crafter/README.md) | Adapting a `draft.md` into a LinkedIn post, Medium article, a set of X posts, or a YouTube video package in the author's voice, told as a story where that helps; rating and rewriting a post for virality; mining rough notes into post ideas | `linkedin_post.md`, `medium_article.md` with `medium_notes.md`, `x_posts.md`, or `youtube_script.md` with `youtube_visuals.md` and `youtube_seo.md`, next to the draft, with unsupported claims and gaps reported in chat; for mining, one folder per idea with a `draft.md` scaffold |

## Installation

Preview or sync using the repository sync scripts:

```bash
uv run scripts/sync_all.py --dry-run
uv run scripts/sync_all.py
```

The skills operate directly in the user's workspace. Bundled reference guides and templates resolve relative to the skill directory; the author's voice profile, `voice.md`, lives in `content-creation/` when the project has that folder, else in the project root.

