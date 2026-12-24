# Voice cloning (local, CPU)

A script goes in, one clip is generated per non-empty line, and the clips are joined into one file with a random 1-2 s pause between lines. Everything runs on the user's computer and stays in the repo:

| Path from repo root | Contents |
|---|---|
| `assets/tools/` | uv, Python, venv, ffmpeg, download cache |
| `assets/models/` | Qwen3-TTS (the voice), Whisper (the clip checker); for Malayalam Mozhi-TTS and OpenVoice |
| `assets/voices/<name>/` | reference recording, transcript, consent note |

These folders ignore themselves in git; the user's original recording elsewhere in the repo does not, so point that out.

This needs a shell on the user's computer. A cloud workspace usually cannot download the model and does not keep it, so if that is all you have, say so instead of setting up there.

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for own-voice` as SKILL.md, section 2, shows. The full download is at most about 4.8 GB of models and 2.5 GB of tools, more if the CPU-only PyTorch index is unreachable; tell the user before.

**Malayalam** needs about 0.35 GB more: add `--language Malayalam`. One of its models asks for a free Hugging Face login; setup prints the steps, which the user does themselves. Never ask for the key in the chat.

## 2. Add a voice (once per voice)

Only clone the user's own voice or that of someone who agreed. If it is unclear whose voice a recording is, ask before adding it. Decline public figures and anyone who has not agreed. `--consent` stores whose voice it is and how they agreed; take it from the user's words and never invent it.

```bash
assets/tools/venv/bin/python SKILL/scripts/clone.py add-voice --name me --audio rec.m4a \
    --text "Exact words spoken in the recording." --consent "my own voice"
```

- Best input: 8-15 s, one speaker, quiet room, no music, in the tone wanted for the narration. The clone copies the delivery, not just the timbre.
- The transcript must be word for word. If the user has none, ask for it or suggest they record a short passage you write for them. A wrong transcript causes garbled or repeated words.
- Verify the transcript and find a cut with `assets/tools/venv/bin/python SKILL/scripts/clone.py check --words rec.m4a --language English`, which prints each word with its times. It can mishear a word, so ask about a mismatch instead of trusting it.
- For a recording over 15 s, use `--start` and `--end` (seconds) to keep 8-15 s of whole sentences, cutting in the silence between them, and pass only the words in that part. `--replace` overwrites a recording.
- **For Malayalam**, add a second recording of the same person speaking Malayalam to the same voice: `add-voice --name me --audio rec_ml.m4a --language Malayalam --consent "..."`. It needs no transcript. Without it the other recording is used alone.

## 3. Generate narration

Save pasted text to a file exactly as given, with its line breaks, since each line becomes one clip.

Before generating, settle with the user: whose voice, where the files go, and the pause length. The user then approves the voice on 1-3 sample clips, then all the clips, and only then are they merged. You cannot hear the audio, so these two stops are the only real quality check. Skip one only if the user asks you to.

```bash
assets/tools/venv/bin/python SKILL/scripts/clone.py speak --voice me --script script.txt --out voiceover/voiceover.wav --work voiceover/_work --language English --dry-run                    # 1. check the text
assets/tools/venv/bin/python SKILL/scripts/clone.py speak --voice me --script script.txt --out voiceover/voiceover.wav --work voiceover/_work --language English --clips-only --only 1-3      # 2. samples, then STOP for approval
assets/tools/venv/bin/python SKILL/scripts/clone.py speak --voice me --script script.txt --out voiceover/voiceover.wav --work voiceover/_work --language English --clips-only                 # 3. all clips, then STOP for approval
assets/tools/venv/bin/python SKILL/scripts/clone.py speak --voice me --script script.txt --out voiceover/voiceover.wav --work voiceover/_work --language English --merge-only                 # 4. join the approved clips

assets/tools/venv/bin/python SKILL/scripts/clone.py check --work voiceover/_work --language English     # after 2 and 3, before each stop
```

1. **Check the text.** `--dry-run` lists the numbered lines and estimated length without loading the model. Look for things a voice reads badly: digits, symbols, acronyms, URLs. Suggest respellings ("2030" to "twenty thirty"), but do not change the user's words without asking.
2. **Samples.** Generate 1-3 lines: the opening, plus any line with a hard name, acronym or number (`--only 1,8,15`). One is enough for a script under about 5 lines. Give the user the paths in `_work/review/` and ask about likeness, pace and pronunciation, then wait. If the voice itself is wrong, fix the reference recording (see troubleshooting), because redoing lines will not help. If one line is off, redo it. Show new samples after any change.
3. **All clips.** Approved samples are reused. The script prints the time left after each line: about 2 s of compute per second of audio on an Apple M5, 7 s or more on older CPUs. Run it in the background; if it is interrupted, repeat the same command to continue. With 24 GB of memory and 8 or more cores, two runs with separate ranges (`--only 1-15`, `--only 16-30`) at the same time finish sooner; do not combine that with `--redo`, and finish with one plain `--clips-only`. Then run `check`, give the user the clips to listen to first (`CHECK` and `LISTEN` lines, with what the script says and what was heard), and wait for them to approve or name lines to redo.
4. **Merge.** Run only after the user has approved the clips. It never generates anything, and stops if a clip is missing or is not the version in `review/`. It prints when each line starts: offer to update chapters, shot lists or subtitles that were timed from an estimate.

- `check` transcribes the clips with a small local model and lists words that differ from the script and clips that are clearly louder or quieter. It often mishears clear speech, so present its list as "listen to these first", never as errors, and do not redo a line because of it alone.
- `review/04.wav` is line 4 of the dry run (`04a`, `04b` if the line was split), with its text in `04.txt`. They are copies, so do not edit them.
- Keep `--voice`, `--language`, `--seed` and `--work` the same in every step, or finished clips will not be found.
- Without `--clips-only`, `speak` generates and merges in one go. `--only` never merges.

Options: `--pause-min` and `--pause-max` (default 1.0 and 2.0; 0.4 and 0.9 suit YouTube pacing) can be changed at the merge without regenerating. So can `--hold 3=2,16=1`, which sets an exact pause after a line; check the script's shot list for silences it asks for. `--seed` changes both voice takes and pauses. Also `--threads`. Output can be .wav, .mp3, .m4a or .flac.

`<script>` tags and blank lines are ignored. A line over 500 characters is split at sentence ends with a 0.3 s gap. For audiobooks, make one script and one output file per chapter, each with its own `--work` folder.

### Fixing lines

- Bad take: add `--redo 4` or `--redo 2,5-7` to the `--clips-only` command, and have the user approve the new take. Only those lines are generated, and the other pauses stay the same.
- Changed wording: edit the script and rerun. Only changed lines are generated.
- The output ends with `CHECK line N` for clips that ran on or came out too short. Pass these on to the user. You cannot hear the audio, so never claim that it sounds right.

`<output name>_clips/manifest.json` (or `manifest.json` in the `--work` folder) maps each line to its clip, start time and pause.

## 4. Malayalam

Same commands and the same two stops, with `--language Malayalam` everywhere. What differs:

- A ready-made voice (Arjun) reads the line and the user's voice is laid over his. Pronunciation, rhythm and feeling are Arjun's, only the sound of the voice is the user's. Say so before the samples: it is not a copy of how they speak.
- Write the script in Malayalam letters. Numbers and single English words are read correctly as they are, so do not respell them.
- It is fast, about 0.5 s of work per second of speech. Make all clips in one run, without `--only` ranges side by side.
- `check` measures only speed, level and gaps, because nothing here understands Malayalam. So the user listens to **every** clip.
- `--redo` moves the melody: the first redo is livelier, the second calmer, the third very lively, the fourth like the original.
- The merge prints a credit that the licence asks for in the video's description, and saves it as `<output name>_credit.txt`. Give it to the user.

## 5. Dubbing

Input is an .srt in the target language. If it is in the original language, translate it first: keep the cue numbers and timings, and keep each line short enough to say in its slot. Show the user the translation before generating.

```bash
assets/tools/venv/bin/python SKILL/scripts/clone.py dub --voice me --srt spanish.srt --language Spanish --out output/es.wav --video input.mp4
```

Clips start at their subtitle times and are sped up by at most 1.25x (`--max-speed`) to fit. `LATE cue N` means the previous cue is too long, so shorten that text and rerun. `--video` also writes a copy of the video with its whole audio track replaced, music and effects included. There is no lip sync.

Languages: Chinese, English, Japanese, Korean, German, French, Russian, Portuguese, Spanish, Italian, Malayalam. Set `--language` explicitly, because short lines can be misdetected. For Tamil and Hindi use the voice flow, with a ready-made voice; it does not dub subtitles. Tell the user if they need another language that is not listed.

## Problems

Read `references/own-voice_problems.md` for slow runs, memory errors, failed downloads or poor voice quality.
