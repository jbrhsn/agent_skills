# Transcribe

The words of a recording or a video as text and subtitles, heard on the user's computer.

**Is it the first step of something else?** Shorts, an edit of raw footage and a storyboard listen by themselves; go to that guide instead. This flow is for somebody who wants the text or the subtitles.

## Setup

Run `bash SKILL/scripts/setup.sh --check --for transcribe` as SKILL.md, section 2, shows.

## Listen

```bash
assets/tools/venv/bin/python SKILL/scripts/transcribe.py talk.mp4 --language English      # Windows: assets\tools\venv\Scripts\python.exe
```

It writes three files beside the recording (`--out FOLDER` for another place) and never over existing ones: `talk.txt`, paragraphs with their time; `talk.srt`, subtitles of at most two lines; `talk_words.json`, the time of each word. Twenty minutes take about three; run longer ones in the background.

- **Language:** Chinese, English, French, German, Italian, Japanese, Korean, Portuguese, Russian, Spanish, or `Auto`. Ask if you do not know it.
- **Malayalam, Tamil, Hindi and other Indian languages do not work:** the small model cannot follow them. Say so. If the user has the text already, the storyboard flow can time a voiceover made here with it.
- It does not tell speakers apart and does not translate. For subtitles in another language, translate the `.srt` yourself: keep numbers and times, and show the user the result.

## Correct, then hand over

Read `talk.txt` once. The model is small: it mishears names, numbers and special terms. Correct what the sense makes certain, list the rest for the user with its time, and pass on every `CHECK` line. **Never guess a name or a number.** Remove or smooth nothing else, unless the user wants a cleaned text; then write that to a new file.

After corrections in `talk.txt` make the subtitles again. They keep their times:

```bash
assets/tools/venv/bin/python SKILL/scripts/transcribe.py talk.mp4 --text talk.txt
```

Give the user the paths, and say that you have not heard the recording.
