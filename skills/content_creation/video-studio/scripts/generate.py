"""A voiceover in a ready-made voice, on the CPU. Everything is kept in one folder, and every command knows what was settled before.

  start      --dir VIDEO/voiceover --script SCRIPT --language English     check the text
  voices     --dir DIR [--all]                                          the voices to choose from
  audition   --dir DIR [--voices A,B,C]                                 the first lines in up to three voices, then STOP
  clips      --dir DIR --voice A [--redo 4] [--pick 4=2] ...            one clip per line and a check, then STOP
  merge      --dir DIR [--pause 0.5-1] [--hold 3=2]                     join the approved clips
  next       --dir DIR                                                  where things stand and what comes next
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean

import narrate
from engines import LANGUAGES, MOZHI, SCRIPTS, credit, engine, styles_of, voices
from narrate import SR, estimate_seconds
from repo_env import INDIC, die, keep_out_of_git, repo_root
from whisper_words import UNHEARD

SEED = 7


class Take:
    """What was settled for this voiceover, in _work/voiceover.json."""

    def __init__(self, folder, new=False):
        self.folder, self.work = Path(folder), Path(folder) / "_work"
        self.file, self.out = self.work / "voiceover.json", Path(folder) / "voiceover.wav"
        if not new and not self.file.is_file():
            die(f"nothing was started in {folder}; run `start --dir {folder} --script SCRIPT --language LANGUAGE` first")
        self.d = json.loads(self.file.read_text(encoding="utf-8")) if self.file.is_file() else {}
        script = Path(self.d.get("script", ""))
        if self.d.get("script") and not script.is_file():       # named from another folder than this one
            self.d["script"] = str(next((up / script for up in self.folder.resolve().parents if (up / script).is_file()), script))

    def save(self, **new):
        self.d.update(new)
        keep_out_of_git(self.work)
        self.file.write_text(json.dumps(self.d, ensure_ascii=False, indent=1), encoding="utf-8")

    @property
    def lines(self):
        return narrate.script_of(self.d["script"])

    def by_line(self, key):
        """Settings of single lines belong to the words, so that they move along when a line is added above."""
        return {n: v for n, line in enumerate(self.lines, 1) if (v := self.d.get(key, {}).get(mark(line))) is not None}

    def engine(self, root, voice=None):
        return engine(root, self.d["language"], voice or self.d["voice"], pace=self.d.get("pace", 0.0), paces=self.by_line("paces"),
                      style=self.d.get("style") or "book", styles=self.by_line("styles"))


def mark(line):
    return hashlib.sha1(line.encode()).hexdigest()[:12]


def settings(spec, lines, read, what):
    """"3=happy,5-7=sad" -> {words of line 3: "happy", ...}"""
    out = {}
    for part in filter(None, (spec or "").split(",")):
        where, eq, value = part.partition("=")
        if not eq:
            die(f"cannot read '{part}'; use LINE={what}, for example 3={what} or 5-7={what}")
        for n in narrate.parse_ranges(where, len(lines)):
            out[mark(lines[n - 1])] = read(value.strip())
    return out


def a_pace(text):
    try:
        v = float(text)
    except ValueError:
        die(f"'{text}' is not a pace; use a number from -0.3 (slower) to 0.3 (faster)")
    return v if -0.3 <= v <= 0.3 else die("a pace goes from -0.3 (slower) to 0.3 (faster)")


def a_style(text, offered, voice):
    if text == "normal":
        return None                                 # forget the setting
    if not offered:
        die(f"{voice} has no styles; choose a voice that has them (`voices --all`), or change the pace or the punctuation")
    if text in offered:
        return text
    others = [v for v in MOZHI if text in MOZHI[v][1]] if voice in MOZHI else []
    die(f"{voice} has no style '{text}'; use one of: normal, {', '.join(s for s in offered if s != 'book' or voice == 'expressive')}"
        + (f". It can be spoken by {', '.join(others)}: ask the user" if others else ""))


def problems(lines, language):
    """What a voice of this language cannot read or may read badly."""
    letters = "".join(c for line in lines for c in line if c.isalpha())
    own = SCRIPTS.get(language, "A-Za-z\u00c0-\u024f")
    share = len(re.findall(f"[{own}]", letters)) / max(1, len(letters))
    if share < 0.5:
        die(f"this script is not written in {language} letters. Translate it into {language}, show the user the translation, save it as a new file "
            "beside the script and use that" if language != "English" else "this script is not in English letters; give its language with --language")
    out = []
    for n, line in enumerate(lines, 1):
        words = [w.strip(".,;:!?\"'()।") for w in line.split()]
        if language == "English":
            odd = [w for w in words if re.search(r"\d|[^\x00-\u024f\u2010-\u2027]|://|\w\.\w", w) or (len(w) > 1 and w.isupper())]
        else:
            odd = [w for w in words if re.search(r"[A-Za-z]|\d|[^\x00-\x7f" + INDIC + "\u2010-\u2027।]", w)]
        if odd:
            out.append(f"line {n}: " + ", ".join(dict.fromkeys(odd)))
    return out


def start(a, root):
    language = a.language.capitalize()
    if language not in LANGUAGES:
        die(f"no voice for {a.language}; there is {', '.join(LANGUAGES)}")
    lines = narrate.script_of(a.script)
    odd = problems(lines, language)
    t = Take(a.dir, new=True)
    if t.d.get("language", language) != language:
        t.d = {}
    t.folder.mkdir(parents=True, exist_ok=True)
    t.save(script=str(Path(a.script)), language=language)
    secs = sum(estimate_seconds(x) for x in lines)
    print(f"{len(lines)} lines, about {(secs + (len(lines) - 1) * 0.75) / 60:.1f} min with pauses. One clip per line of the script.")
    if odd:
        print("The voice may read these numbers, symbols or words badly. Leave them, and ask the user to listen to them in the clips:")
        print("\n".join("  " + x for x in odd))
    tell_next(t, root)


def show_voices(a, root):
    language = Take(a.dir).d["language"] if a.dir else (a.language or die("give --dir or --language")).capitalize()
    if language not in LANGUAGES:
        die(f"no voice for {a.language}; there is {', '.join(LANGUAGES)}")
    all_of = voices(root, language)
    for name, about in all_of if a.all else all_of[:3]:
        print(f"{name}: {about}")
    if len(all_of) > 3 and not a.all:
        print(f"{len(all_of) - 3} more with --all")


def known_voice(root, language, name):
    names = {v.lower(): v for v, _ in voices(root, language)}
    return names.get(name.strip().lower()) or die(f"no voice '{name}' for {language}; `voices --all` lists them")


def audition(a, root):
    import numpy as np
    import soundfile as sf
    t = Take(a.dir)
    language, lines = t.d["language"], t.lines
    chosen = [known_voice(root, language, v) for v in a.voices.split(",")] if a.voices else [v for v, _ in voices(root, language)][:3]
    if len(chosen) > 3:
        die("three voices at a time; more are hard to compare")
    few, secs = [], 0.0
    for n, line in enumerate(lines, 1):
        few.append((n, line))
        secs += estimate_seconds(line)
        if secs > 12 or len(few) == 3:
            break
    folder = t.work / "auditions"
    folder.mkdir(exist_ok=True)
    print(f"Lines 1 to {len(few)} of the script:")
    about = dict(voices(root, language))
    for name in chosen:
        e, parts = t.engine(root, name), []
        for n, line in few:
            wav, _ = e.say(narrate.split_long(line, 500)[0], SEED, n)
            parts += [wav, np.zeros(int(0.7 * SR), "float32")]
        file = folder / f"{name.lower().replace(' ', '_')}.wav"
        sf.write(file, np.concatenate(parts[:-1]), SR, subtype="PCM_16")
        print(f"  {name} ({about[name]}): {file}")
    t.save(auditioned=sorted({*t.d.get("auditioned", []), *chosen}))
    print("STOP: ask the user to listen and choose a voice, then run `clips --voice NAME`. You cannot hear them, so do not recommend one by its sound.")


def clips(a, root):
    t = Take(a.dir)
    lines, language = t.lines, t.d["language"]
    if a.voice:
        t.d["voice"] = known_voice(root, language, a.voice)
    if not t.d.get("voice"):
        die("no voice was chosen yet; run `audition`, let the user choose, then give --voice")
    known_voice(root, language, t.d["voice"])       # a voice may have been taken out since
    offered = styles_of(language, t.d["voice"])
    style = lambda text: a_style(text, offered, t.d["voice"])
    if a.pace is not None:
        t.d["pace"] = a_pace(a.pace)
    if a.style:
        t.d["style"] = style(a.style)
    t.d["paces"] = {**t.d.get("paces", {}), **settings(a.paces, lines, a_pace, "0.1")}
    t.d["styles"] = {**t.d.get("styles", {}), **settings(a.styles, lines, style, "happy")}
    t.d["styles"] = {k: s for k, s in t.d["styles"].items() if s}
    lost = {n: s for n, s in t.by_line("styles").items() if s not in offered}
    if offered and lost:
        print(f"{t.d['voice']} cannot speak these styles, so the lines are read plainly: " + ", ".join(f"{n}={s}" for n, s in sorted(lost.items())))
    redo = narrate.parse_ranges(a.redo, len(lines))
    picks = {n: int(v) for n, v in narrate.parse_holds(a.pick, len(lines)).items()}
    e = t.engine(root)
    results = narrate.render(e, narrate.units_of(lines), t.work, redo, picks)
    infos = [i for _, i in results]
    narrate.write_review(t.work, infos, False, say=False)
    t.save()
    review = t.work / "review"
    made = f", made in {e.compute:.0f} s" if e.compute >= 1 else ""
    print(f"{len(infos)} clips, {sum(i['seconds'] for i in infos):.0f} s of speech{made}: {review} (the file number is the line number)")
    for i in infos:
        if i["check"]:
            print(f"CHECK line {i['line']}: {i['check']}")
    import check_clips
    check_clips.check(root, review, language, words=language not in UNHEARD)
    if redo:
        n = min(redo)
        print(f"Three new takes of line {', '.join(map(str, sorted(redo)))}: {review / 'takes'}. To use {n:02d}_take2.wav, for example: `clips --pick {n}=2`. Until then the old one stays.")
        if moods := getattr(e, "MOODS", None):
            numbers = sorted({int(p.stem.rpartition("take")[2]) for p in (review / "takes").glob(f"{n:02d}*_take*.wav")})
            print("The takes differ in melody: " + ", ".join(f"take {k} {moods[k % len(moods)]}" for k in numbers) + ".")
    print("STOP: ask the user to listen to the clips and to approve them or name lines to change. Then `merge`.")


def merge(a, root):
    t = Take(a.dir)
    if not t.d.get("voice"):
        die("there are no clips yet; run `next`")
    known_voice(root, t.d["language"], t.d["voice"])
    m = re.fullmatch(r"(\d+(?:\.\d+)?)(?:-(\d+(?:\.\d+)?))?", a.pause or t.d.get("pause", "0.5-1"))
    if not m or float(m[1]) > float(m[2] or m[1]):
        die("--pause is one number or a range in seconds, such as 0.5-1")
    lines = t.lines
    if a.hold is not None:
        t.d["holds"] = {mark(lines[n - 1]): s for n, s in narrate.parse_holds(a.hold, len(lines)).items()}
    e = t.engine(root)
    results = narrate.render(e, narrate.units_of(lines), t.work, cached_only=True)
    narrate.require_reviewed(t.work, [i for _, i in results], "`clips`")
    infos = narrate.merge(root, t.work, t.out, results, t.by_line("holds"), float(m[1]), float(m[2] or m[1]), SEED)
    narrate.print_starts(infos)
    t.save(pause=m[0], merged=state(t))
    if text := credit(t.d["language"], t.d["voice"]):
        file = t.folder / "voice_credit.txt"
        file.write_text(text + "\n", encoding="utf-8")
        print(f"The licence asks for this credit in the video's description (also in {file}):\n  {text}")
    tell_next(t, root)


def state(t):
    """Changes when the script, the voice, a take or a setting changes."""
    takes = t.work / "takes.json"
    return hashlib.sha1(json.dumps([t.lines, takes.read_text() if takes.is_file() else ""] + [t.d.get(k) for k in
                        ("voice", "pace", "paces", "style", "styles")], sort_keys=True).encode()).hexdigest()[:16]


def tell_next(t, root):
    d, run = t.d, f"generate.py {{}} --dir {t.folder}"
    if not d.get("voice"):
        step = ("ask the user to choose one of the voices in " + str(t.work / "auditions") + ", then " + run.format("clips") + " --voice NAME") if d.get("auditioned") else run.format("audition")
    elif t.out.is_file() and d.get("merged") == state(t):
        step = f"done: {t.out}. For a video go on with the storyboard flow: `storyboard.py words --dir {t.folder.parent / 'storyboard'} --audio {t.out} --script {d['script']} --manifest {t.work / 'manifest.json'} --language {d['language']}`"
    elif (t.work / "review").is_dir():
        step = "if the user approved the clips: " + run.format("merge") + ". If the script or a line changed: " + run.format("clips")
    else:
        step = run.format("clips")
    print(f"NEXT  {step}")


def show_next(a, root):
    if not (Path(a.dir) / "_work" / "voiceover.json").is_file():
        print(f"Nothing was started in {a.dir}.\nNEXT  generate.py start --dir {a.dir} --script SCRIPT --language LANGUAGE   (SCRIPT: the text file to read; LANGUAGE: {', '.join(LANGUAGES)})")
        return
    t = Take(a.dir)
    print(f"{t.d['script']}: {len(t.lines)} lines, {t.d['language']}, voice {t.d.get('voice', 'not chosen')}")
    tell_next(t, root)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--root", help="repo root (default: git top level of the current folder)")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def command(name, fn, needs_dir=True):
        p = sub.add_parser(name)
        p.set_defaults(fn=fn)
        p.add_argument("--dir", required=needs_dir, help="folder of this voiceover, such as test7/voiceover")
        return p
    p = command("start", start)
    p.add_argument("--script", required=True)
    p.add_argument("--language", required=True, help=", ".join(LANGUAGES))
    p = command("voices", show_voices, needs_dir=False)
    p.add_argument("--language")
    p.add_argument("--all", action="store_true")
    p = command("audition", audition)
    p.add_argument("--voices", help="up to three names, such as Easton,Hugh")
    p = command("clips", clips)
    p.add_argument("--voice")
    p.add_argument("--redo", help="make three new takes of these lines, e.g. 3 or 2,5-7")
    p.add_argument("--pick", help="use this take of a line, e.g. 4=2")
    p.add_argument("--pace", help="whole script: -0.3 (slower) to 0.3 (faster)")
    p.add_argument("--paces", help="single lines, e.g. 3=-0.1,8=0.1")
    p.add_argument("--style", help="whole script, for a voice with styles; `voices --all` lists them")
    p.add_argument("--styles", help="single lines, e.g. 3=happy,7=sad")
    p = command("merge", merge)
    p.add_argument("--pause", help="seconds between lines, at random in this range (default 0.5-1)")
    p.add_argument("--hold", help="exact pause after a line in seconds, e.g. 3=2,16=1.5")
    command("next", show_next)
    a = ap.parse_args()
    a.fn(a, repo_root(a.root))


if __name__ == "__main__":
    main()
