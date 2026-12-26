---
name: video-studio
description: Makes videos and their sound locally, from idea to finished film and upload text, or any single step. Finds proven topics and studies viral or reference videos; writes video scripts in the author's voice, shot lists, rated YouTube titles, descriptions, tags and chapters; voiceover or text to speech in ready-made voices or the user's own cloned voice (English, Malayalam, Tamil, Hindi and more), dubbing; transcripts; sound effects; storyboards; faceless or animated films with music; edits raw footage; cuts Shorts, Reels or TikToks from a long video or podcast. Use when the user wants to write, plan, create, edit, cut, caption or render a video, wants a video script, clips, narration, an audiobook, subtitles, a sound or SFX, a storyboard, a YouTube title or description, or asks what to make a video about or why one went viral, even if they name only one step or no video, such as a click sound for an app. Not for thumbnails or other still pictures, written posts or articles, or composing music.
argument-hint: "[flow] [file or folder]"
---

# Video studio

Eleven flows in one skill. Each works alone, and together they make a film from an idea. Everything runs on the user's computer; only setup, the topic flow and the search for free media use the internet.

**This page only finds the flow. Read the flow's guide before you run anything:** the commands, their order and the places to stop stand there, not here. Read only the guides of the flows you use, each when its step begins.

## 1. Find the flow

| The user wants | Flow | Guide |
|---|---|---|
| to know what to make a video about; why a video worked; the style of a reference video | topic | `flows/topic.md` |
| a script for a video or Short, from a draft, notes, a post or an idea; a review of one; a shot list for a film they shoot or edit themselves | script | `flows/script.md` |
| a voiceover, narration or text to speech in a ready-made voice; Tamil or Hindi speech | voice | `flows/voice.md` |
| their own or a consenting person's voice; dubbing from subtitles | own-voice | `flows/own-voice.md` |
| the words of a recording or video as text, or subtitles for it | transcribe | `flows/transcribe.md` |
| a sound effect or ambience, for a video, an app or a game | sounds | `flows/sounds.md` |
| a storyboard or visual plan; pictures for a voiceover or for music | storyboard | `flows/storyboard.md` |
| a film built from a storyboard; a change to a beat or clip of it | render | `flows/render.md` |
| their own raw footage or recording cut, cleaned or turned into a video | edit | `flows/edit.md` |
| Shorts, Reels or clips from a finished long video | shorts | `flows/shorts.md` |
| a YouTube title, description, chapters, tags or upload settings | publish | `flows/publish.md` |

- **Called with a flow's name** ("shorts talk.mp4"): go to that guide at once.
- **One step asked for, one step done.** Somebody who wants a voiceover gets a voiceover. Name what could come next in one sentence and do not start it.
- **Two flows fit?** Raw footage that needs mistakes removed is `edit`; a finished talk from which parts are taken is `shorts`. No voice named: `voice`; "my voice": `own-voice`. A shot list for somebody who films or edits by hand is `script`; pictures that are to be rendered here are `storyboard`. Ask only if it stays unclear, with one question.
- **Not here:** thumbnails, covers, logos and other still pictures; written posts and articles; composing music (the user brings it). See "Help from other skills" in section 3.

### A whole film

| What is there | Order |
|---|---|
| only an idea | topic (if the subject is open), script, voice or own-voice, storyboard, render, publish |
| a script | voice or own-voice, storyboard, render, publish |
| an idea and music, no voice | storyboard, render, publish |
| raw footage | edit (it leads through storyboard and render), publish |
| a finished long video | shorts (it leads through storyboard and render) |

Missing sounds are made with `sounds` along the way. One folder per video holds everything: `youtube_script.md`, `youtube_seo.md`, `voiceover/`, `edit/`, `storyboard/`, `production/`, `shorts/`. Tell the user the order before you begin.

## 2. Begin, or go on

In every command, `SKILL` stands for the full path of this folder, and names in capitals such as `VIDEO` for the user's own. Run commands from the root of the user's repo: everything the skill downloads goes there, tools to `assets/tools/` and models to `assets/models/`, once for all flows, and the commands name those folders from the root. Setup prints the root it uses as `Repo root`. The script and publish flows need no setup.

```bash
bash SKILL/scripts/setup.sh --check --for shorts                                          # macOS, Linux; the flow you need
powershell -ExecutionPolicy Bypass -File SKILL\scripts\setup.ps1 --check --for shorts     # Windows
```

It looks only at what that flow needs, with the flows it builds on. If something is missing, tell the user the size it prints, then run it without `--check`, in the background; it goes on where it stopped. If network access is blocked, ask the user to approve the command.

**Where downloads go.** Setup puts every tool, package, font and model into `assets/tools/` or `assets/models/` of the user's repo and gives each folder a `.gitignore` that keeps it out of Git. Let setup do it: do not install with `brew`, a global `pip` or `npm`, or into this skill's folder, because the user should be able to see, share and delete everything in one place. Never commit these folders, and do not remove their `.gitignore` files.

Every other command starts with the Python that setup put into the repo, `assets/tools/venv/bin/python`. On Windows that is `assets\tools\venv\Scripts\python.exe`.

**Work begun before, a new conversation, or after a long one was summarized:**

```bash
assets/tools/venv/bin/python SKILL/scripts/studio.py next VIDEO        # the folder of the video
```

It says how far each flow is, what comes next and which guide to read. Read that guide again even if you know it from before the summary. Do not explore the folder instead.

## 3. Rules for every flow

- **The stops belong to the user.** Where a guide says stop or wait, show what it names and wait for their answer. Approve only what they said yes to in this conversation, never on their behalf, also when they asked for the whole film at once. Skip a stop only if they ask you to skip that one.
- **You cannot hear.** Never say that a voice, a sound or the music is good. Say what you measured, and ask them to listen.
- **Nothing slow before a yes** to what it is made from. A cheap version first, then the real one once.
- **Only real things:** no invented numbers, names, quotes or experiences. Views are never promised.
- **Private stays private.** Recordings, voices and screens are not uploaded. Clone only the user's own voice or that of a person who agreed.
- **Free material** only under CC0 or CC BY, with its credit; music, logos and photos of real people come from the user.
- **Keep it cheap.** Do not read scripts, logs, `.json` files or whole HTML pages: the commands print what matters. Look at the collages they name, not at single frames. Run what takes over a minute in the background and wait for its own message.
- **Commands** stand in full in the guides; run them as they are, without shell variables, which a new shell forgets. Where a guide or a script's output gives only a step (`build`) or a short form (`storyboard.py build ...`), put `assets/tools/venv/bin/python SKILL/scripts/` and the script's name before it.
- **`FIX` lines** must go. **`CHECK` lines** are solved, or you have a reason and tell the user.
- **Help from other skills.** This skill can make a whole film alone: simple drawings as SVG, free pictures and sounds, or files from the user. When a beat needs more than that (painted scenery, a realistic object, a cut-out photo, a detailed diagram), or the user wants something this skill does not make (a thumbnail, a post about the film), look through the skills you have for one that does it, by what it does. Give it the subject, the size in pixels, the film's colours and drawing style, whether the ground must be see-through, and the path for the file. Look at what comes back in its place in the film. No such skill: go on with your own means, or tell the user in one line what is missing. Never hold up a film for it.
- Changes go to the source (script, `cut.md`, `storyboard.md`, a drawing), never to the finished file. Collect the user's wishes and make them together.

## 4. All reference files

The guides say when each is needed; do not read them ahead.

| Flow | File | Read it |
|---|---|---|
| topic | `references/topic_writing.md` | before writing `topics.md` |
| topic | `references/topic_style.md` | before writing `video_style.md` or `ideas.md` |
| script | `references/script_author.md` | when the source holds no experience or opinion of the user, or a true moment to tell |
| script | `references/script_shots.md` | when the user films or edits the video by hand |
| own-voice | `references/own-voice_problems.md` | when it is slow, fails or sounds wrong |
| sounds | `references/sounds_design.md` | when no preset fits and you write a sound |
| storyboard | `references/storyboard_quick.md` | always, before the first beat |
| storyboard | `references/storyboard_no-voice.md` | for a film without a voice |
| storyboard | `references/storyboard_direction.md` | to choose or change a look, or without an idea for a picture |
| storyboard | `references/storyboard_format.md` | for an option the quick page does not explain |
| render | `references/render_custom.md` | when a drawing or move needs code |
| edit | `references/edit_cutting.md` | before writing `cut.md` |
| edit | `references/edit_screen.md` | with a screen recording |
| edit | `references/edit_direction.md` | before the direction board |
| shorts | `references/shorts_moments.md` | before choosing the moments |
| shorts | `references/shorts_storyboard.md` | before finishing the storyboards |
