# video-studio

<p align="center">
  <img src="../../../assets/readme/hero-video-studio.svg" alt="From an idea to a finished film, made on your computer" width="100%">
</p>

Makes videos and their sound on your own computer. It covers the whole way from "what should I make a video about?" to the finished film and its upload text, and every step also works alone. It stands on its own: it draws simple pictures, finds free ones and makes sounds itself. Where another installed skill can do better, such as a painted backdrop or the thumbnail, the agent is told to look for one and use it. In this repo that is [image-studio](../image-studio/README.md) for still pictures and [content-crafter](../content-crafter/README.md) for written posts.

The skill's stance: you decide, and nothing slow runs before you said yes to what it is made from. It never claims that something sounds good, because it cannot hear; it asks you to listen. It never makes up your numbers, results or stories, and never promises views.

## How it works

<p align="center">
  <img src="../../../assets/readme/diagram-video-studio.svg" alt="Write the script, speak it, show it, publish it" width="100%">
</p>

`SKILL.md` only finds the flow you need. The agent then reads that flow's guide, so a sound effect does not cost the reading of a film. Ask for one step and you get one step.

| Flow | You get |
|---|---|
| topic | 5-8 topics that already worked for others, with evidence; or the style of a reference video and ten ideas from it |
| script | `youtube_script.md`, only spoken words; a shot list if you film or edit by hand |
| voice | a voiceover in a ready-made voice: English, Malayalam, Tamil, Hindi |
| own-voice | a voiceover in your cloned voice, or a dub from subtitles; 11 languages |
| transcribe | the text and subtitles of a recording |
| sounds | sound effects and ambience, also for apps and games |
| storyboard | a plan of every beat, playing in time with the voice |
| render | the clips and the finished film, with subtitles |
| edit | your raw footage cut, cleaned and turned into a film |
| shorts | upright clips from a long video |
| publish | rated titles, description, chapters, tags, upload settings, a brief for the thumbnail |

Everything for one video lies in one folder. In a new conversation, say which folder it is; the agent asks the skill where the video stands and goes on there.

## External dependencies

The script and publish flows need nothing. The others download their tools once, after telling you the size. Everything goes into the root of the repo you work in, never into the skill's folder or a global install:

| Folder | Holds | Comes from |
|---|---|---|
| `assets/tools/` | uv, Python, Python packages, ffmpeg, Node, HyperFrames, fonts, headless Chrome, download cache | astral.sh, GitHub, PyPI, PyTorch, npm, Google |
| `assets/models/` | speech, voice and picture models | Hugging Face |
| `assets/voices/` | your cloned voices | made here |
| `assets/kits/` | looks you saved from finished films | made here |

**How it works.** The agent runs a check that changes nothing, tells you what is missing and how big it is, then installs only what the flow needs. A stopped model download goes on where it stopped.

**Git.** Setup writes a `.gitignore` into each folder it creates under `assets/tools/` and `assets/models/`, so nothing in them is committed; `assets/voices/` gets one too, because recordings are personal. Your repo's own `.gitignore` is not changed.

**Removing it.** Delete `assets/tools/` and `assets/models/`; the next setup fetches them again. Other skills in the repo may share them. Keep `assets/voices/` and `assets/kits/`, which cannot be downloaded again.

**What can lie outside the repo.** If a complete copy of a model is already in your Hugging Face cache, it is copied instead of downloaded. The AI sound engine uses an earlier copy in `~/.cache` where it is. A Hugging Face login, needed only for the Malayalam voices, is saved by their own tool in your home folder. Outside a Git repo, the nearest project folder is used.

| Flow | Tools | Models |
|---|---|---|
| sounds | 0.2 GB; the optional AI engine 1.2 GB more | none |
| render | 0.3 GB, 0.6 GB unpacked | none |
| voice | 0.7 GB | 0.1-0.4 GB per language |
| transcribe, storyboard | 1.5 GB | 0.3 GB |
| topic | 1.5 GB | 0.65 GB |
| shorts | 1.5 GB, plus render | 0.3 GB |
| edit | 1.8 GB, plus render | 0.7 GB |
| own-voice | 2.5 GB | 4.8 GB, plus 0.35 GB for Malayalam |

Flows share what they have in common, so the sizes do not add up.

**Versions are fixed,** so that a new release cannot break a setup that worked. Python packages, Node packages, Chrome and models are listed in `scripts/needs.json`; `imageio-ffmpeg` and `huggingface_hub` in `scripts/setup.py`; uv in `scripts/setup.sh` and `scripts/setup.ps1`. What those Python packages bring along themselves is not fixed. When you raise a version, check that the whole set still fits together: all flows share one environment. `transformers` stays at 4.57.3 because `qwen-tts` asks for exactly that. `yt-dlp` is the one to raise when the topic flow can no longer read YouTube pages.

## What to know before you use it

- **Internet:** only setup, the topic flow and the search for free sounds and pictures go online. Recordings, voices and screens are not uploaded.
- **Voices:** it clones only your own voice or that of someone who agreed. The Malayalam voices need a free Hugging Face login, which you do yourself.
- **Credits:** the Malayalam, Tamil and Hindi voices and some free sounds ask for a line in your description. The skill gives you the text.
- **The AI sound engine** has its own licence, with limits on commercial use. It asks before installing it.
- **Computers:** macOS, Linux and Windows. Intel Macs will probably fail, because PyTorch no longer supports them. The AI sound engine is made for macOS and Linux.
- **Models:** a small model can carry out the flows. Choosing pictures, the cut and the direction goes better with a stronger one; the render guide says where to hand over.

## Files

| Path | Purpose |
|---|---|
| `SKILL.md` | Finds the flow; setup and the rules for all flows |
| `flows/` | One guide for each flow, with its commands and stops |
| `references/` | Craft and formats, each named after its flow and read at the step that needs it |
| `scripts/` | Programs the guides call; `check_script.py` checks script, shot list and upload text without any setup |
| `assets/looks/` | Three finished looks with example storyboards, drawings and sounds |

`argument-hint` in the frontmatter is a Claude Code extension: it shows that the skill takes a flow and a file. Other platforms ignore it.

## Example requests

> What should I make a video about? My niche is studying with ADHD.

> Turn `draft.md` into a faceless video of about four minutes.

> Write a 40-second Short from `medium_article.md`.

> Read `script.md` aloud in a calm English voice.

> Cut the mistakes out of `raw/talk.mov` and turn it into a video.

> Make five Shorts from `podcast.mp4`.

> Give me titles and a description for `videos/backup/`.

> I need a soft click sound for my app.
