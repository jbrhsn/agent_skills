# Content Creation Skills

<p align="center">
  <img src="../../assets/readme/hero-content.svg" alt="Your draft, ready to publish as an article, a post or a video" width="100%">
</p>

Three skills, one area each: **content-crafter** writes, **image-studio** makes still pictures, **video-studio** makes films and sound. Each works alone. Together they turn one draft into posts, pictures and a video.

<p align="center">
  <a href="content-crafter/README.md"><img src="../../assets/readme/card-content-crafter.svg" alt="content-crafter: Adapts your draft for LinkedIn, Medium or X, in your own voice." width="49%"></a>
  <a href="image-studio/README.md"><img src="../../assets/readme/card-image-studio.svg" alt="image-studio: Makes and edits still pictures: logos, thumbnails, carousels, diagrams, photos and more." width="49%"></a>
  <a href="video-studio/README.md"><img src="../../assets/readme/card-video-studio.svg" alt="video-studio: Makes videos on your computer, from idea and script to film, Shorts and upload text." width="49%"></a>
</p>

| Skill | Use for | Typical output |
|---|---|---|
| [content-crafter](content-crafter/README.md) | Adapting a `draft.md` into a LinkedIn post, Medium article, or a set of X posts in the author's voice, told as a story where that helps; rating and rewriting a post for virality; mining rough notes into post ideas | `linkedin_post.md`, `medium_article.md` with `medium_notes.md`, or `x_posts.md`, next to the draft, with unsupported claims and gaps reported in chat; for mining, one folder per idea with a `draft.md` scaffold |
| [image-studio](image-studio/README.md) | Any still picture: brand kit, logo, thumbnail, carousel, infographic, cheat sheet, diagram, interactive slides, photo editing, marked-up screenshots and code, drawn scenes and objects, prompts for image generators | PNG, SVG, PDF or one offline HTML page, in a subfolder named after the product, such as `logo/` or `carousel/` |
| [video-studio](video-studio/README.md) | Any step of a video: finding a topic, script, voiceover or your cloned voice, transcript, sound effects, storyboard, rendering, editing raw footage, cutting Shorts, titles and description | One folder per video with `youtube_script.md`, `voiceover/`, `storyboard/`, `production/final.mp4` and `youtube_seo.md` |

## Who does what

Where two skills could meet, one owns the work:

| Work | Owner |
|---|---|
| The text of a post or article; which picture would serve it | content-crafter |
| Carousels, covers, thumbnails, diagrams, image prompts | image-studio |
| Script, title, description and upload text of a video | video-studio |
| Simple drawings inside a film | video-studio; for more it looks for a skill that makes pictures |

The skills do not name each other in what the agent reads. When one needs something outside its area, it tells the agent to look for an available skill that does it, and how to go on if there is none.

## Installation

Preview or sync using the repository sync scripts:

```bash
uv run scripts/sync_all.py --dry-run
uv run scripts/sync_all.py
```

The skills operate directly in the user's workspace. `image-studio` and `video-studio` download their tools and models into `assets/tools/` and `assets/models/` at the root of that repo, share them, and keep them out of Git with a `.gitignore` in each folder; "External dependencies" in their READMEs lists what, from where and how big. `content-crafter` downloads nothing. Bundled reference guides and templates resolve relative to the skill directory; the author's voice profile, `voice.md`, lives in `content-creation/` when the project has that folder, else in the project root.

