# Voice generator

A script goes in, one clip is made per line that is not empty, the user approves the clips, and they are joined with random pauses of 0.5 to 1 second. A minute of English takes about a second, so making things again costs nothing.

| Language | Voices | Emotion |
|---|---|---|
| English | 30 American and British, 12 characters | none to set: it comes from the voice, the punctuation, the pace and the choice between takes |
| Malayalam | five men, four women. Offer `Arjun` and `Vishnu` first | Arjun and Thara: every style. Vishnu: all but surprise. The others: few or none |
| Tamil | `female`, `male`: calm. `expressive`: a woman | `expressive` takes a style per line |
| Hindi | `female`, `male`: calm | none |

**You cannot hear.** Never say that a voice or a clip sounds good, and never skip the two stops below; the user's ear is the only real check. Do not read the scripts, `manifest.json` or `voiceover.json`: the commands print what matters.

## 1. Setup

Run `bash SKILL/scripts/setup.sh --check --for voice --language English` as SKILL.md, section 2, shows, with the language of the voiceover. Only that language is downloaded; others it calls ready were there before. `--language` may be given more than once.

The Malayalam voices need a free Hugging Face login. If setup prints the steps for it, pass them on word for word and wait: only the user can accept the terms, and the key must never come into the chat. Then:

```bash
assets/tools/venv/bin/python SKILL/scripts/generate.py next --dir VIDEO/voiceover
```

`next` says where a voiceover stands and what comes next. Start with it in every new conversation. All state is in the folder given with `--dir`, so later commands need nothing else repeated.

## 2. Start

```bash
assets/tools/venv/bin/python SKILL/scripts/generate.py start --dir VIDEO/voiceover --script VIDEO/youtube_script.md --language English
```

The script holds only spoken words; one line of it becomes one clip. If the user pasted text, save it exactly as given.

- **Another language than the script:** translate it yourself, line for line, into that language's own letters, in the way people speak, with numbers as words. Show the user the translation and wait for their yes. Save it beside the script, such as `youtube_script_malayalam.md`. Never pass a translation on without showing it.
- `start` lists numbers, symbols, acronyms and foreign words, which a voice may read badly. Leave them, and point the user to those lines when they listen. Change the user's words only after asking.

## 3. Voice, then stop

If the user already named a voice ("the expressive one" is enough), or used one before, go to step 4 with it. Otherwise:

```bash
assets/tools/venv/bin/python SKILL/scripts/generate.py audition --dir VIDEO/voiceover                       # three suggested voices
assets/tools/venv/bin/python SKILL/scripts/generate.py audition --dir VIDEO/voiceover --voices Miles,Harper  # or up to three others
```

`voices --dir VIDEO/voiceover --all` describes every voice. Pick by the description: who is watching, how much energy the script has. Give the user the paths and **wait until they choose.**

## 4. Clips, then stop

```bash
assets/tools/venv/bin/python SKILL/scripts/generate.py clips --dir VIDEO/voiceover --voice Easton
```

This makes all clips and checks them. Give the user the folder it prints, and name the `LISTEN` and `CHECK` lines as the ones to hear first; they are hints, often wrong. In Malayalam, Tamil and Hindi nothing here understands the words, so ask the user to listen to every clip. **Wait until they approve or name lines to change.**

All changes go through the same command, and only what changed is made again. Several may go into one call:

| The user says | Add to `clips --dir VIDEO/voiceover` |
|---|---|
| Line 4 sounds off | `--redo 4` makes three takes in `review/takes/`. After they choose: `--pick 4=2`. The output says how they differ, if it is known |
| Too slow, too fast | `--pace 0.1` faster, `--pace -0.1` a little slower, from -0.3 to 0.3. One line: `--paces 3=-0.1` |
| Line 3 should be happy | `--styles 3=happy,7=sad`; back to normal: `3=normal`. The whole script: `--style talk`. Only for voices with styles; `voices --all` lists them |
| A word is said wrong | after asking, write it in the script the way it sounds, then `clips` again |
| Another voice | `--voice Hugh` |
| More feeling in English | shorter sentences, `!`, `?` or `...` in the script after asking; or a livelier voice |

Suggest styles for such a voice yourself, a few lines at most: a style on every line sounds acted. Take them from what the line says: a loss is sad, a win is happy, a twist is surprise; leave plain facts alone. Show the user the list before you use it.

## 5. Merge

Only after the user approved the clips:

```bash
assets/tools/venv/bin/python SKILL/scripts/generate.py merge --dir VIDEO/voiceover
```

`--pause 0.3-0.6` changes the pauses, `--hold 3=2` sets exactly 2 s after line 3 (look in the shot list for silences it asks for). It stops if a clip is missing or is not the one the user had in front of them. The result is `VIDEO/voiceover/voiceover.wav`.

Malayalam, Tamil and Hindi voices are free to use, also for money, but need a credit: give the user the credit text that `merge` prints, for the video's description.

It prints when each line starts and the command for the storyboard flow. Offer to correct chapters, shot lists or subtitles that were timed from an estimate. For those three languages the storyboard needs a font with their letters: `Noto Sans Malayalam`, `Noto Sans Tamil` or `Noto Sans Devanagari`.

## Problems

- **A clip `is suspiciously short` or `much longer than its text`:** `--redo` that line. If it stays, split or join the line in the script.
- **Wrong letters:** `start` refuses a script that is not in the letters of its language.
- **A language that is not listed:** say so. Voice-cloning speaks ten others, in the user's own voice.
- **A download stops:** run setup again; it goes on where it stopped.
