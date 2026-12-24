"""Where a video stands, across all flows. First command of a new conversation.

  studio.py next VIDEO      what is there, what comes next, and which guide to read
"""
import argparse
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True  # keep the skill folder clean

from repo_env import die, neighbour

PARTS = {"voiceover", "edit", "storyboard", "production", "thumbnail", "shorts", "raw", "_work"}
MEDIA = {".mp4", ".mov", ".mkv", ".webm", ".m4v", ".mp3", ".wav", ".m4a", ".md", ".txt", ".srt"}


def stands(v):
    """[(flow, command)] of what was begun here, in the order of a film. `edit` speaks for its storyboard and its film, a film for its storyboard."""
    out, film = [], (v / "production" / "_work" / "status.json").is_file()
    if (v / "_work" / "scan.json").is_file() or (v / "topics.md").is_file() or (v / "_work" / "facts.json").is_file():
        out.append(("topic", ["outlier.py", "next", v]))
    if (v / "voiceover" / "_work" / "voiceover.json").is_file():
        out.append(("voice", ["generate.py", "next", "--dir", v / "voiceover"]))
    if (v / "edit" / "_work").is_dir():
        out.append(("edit", ["edit.py", "next", "--dir", v]))
    elif film:
        out.append(("render", ["produce.py", "next", "--dir", v / "production"]))
    elif (v / "storyboard").is_dir():
        out.append(("storyboard", ["storyboard.py", "next", "--dir", v / "storyboard"]))
    if (v / "thumbnail").is_dir():
        out.append(("thumbnail", ["thumb.py", "next", "--dir", v]))
    if (v / "shorts" / "_work" / "source.json").is_file():
        out.append(("shorts", ["shorts.py", "next", "--dir", v / "shorts"]))
    return out


def show_next(v):
    if not v.is_dir():
        die(f"{v} is not a folder; name the folder of the video")
    if (v / "_work" / "source.json").is_file() and (v / "transcript.md").is_file():        # the folder of the shorts itself
        found = [("shorts", ["shorts.py", "next", "--dir", v])]
    else:
        while v.name in PARTS and v.parent != v:
            v = v.parent
        found = stands(v)
    own = v / "voiceover" / "_work" / "manifest.json"
    if own.is_file() and not any(f == "voice" for f, _ in found):
        print(f"== own-voice (guide: flows/own-voice.md)\n- clips in {own.parent}, " + ("joined in voiceover/voiceover.wav" if (v / "voiceover" / "voiceover.wav").is_file() else "not joined yet") + "\n")
    if not found:
        files = [f.name for f in sorted(v.iterdir()) if f.suffix.lower() in MEDIA]
        print(f"{v}\n- no flow of this skill was begun here" + (f"; files: {', '.join(files[:12])}" if files else "") + ("; raw/ is there, which is for the flow edit" if (v / "raw").is_dir() else "")
              + "\n\nNEXT  choose the flow in SKILL.md, section 1, by what the user wants")
        return
    lines, silent = {}, []
    for flow, cmd in found:
        r = neighbour(*cmd, quiet=True)
        text = (r.stdout + r.stderr).strip()
        if r.returncode:
            silent.append(flow)
        if flow == "voice" and "NEXT  done:" in text and any(f in ("storyboard", "render", "edit") for f, _ in found):       # its next step was taken already
            text = re.sub(r"NEXT  done:.*", "finished, and the storyboard was begun after it", text)
        print(f"== {flow} (guide: flows/{flow}.md)\n{text}\n")
        if re.search(r"step 6|[Cc]lips:", text) and flow == "edit":
            print("guide for the clips and the film: flows/render.md\n")
        lines[flow] = text
    if (v / "production" / "final.mp4").is_file() and "thumbnail" not in lines:
        print("The film is finished and has no thumbnail; offer one (flows/thumbnail.md).")
    if len(found) > 1:
        print("Several flows were used here. Go on with the one the user asks about; otherwise with the last one whose NEXT is not finished.")
    if silent:
        sys.exit(1)


def main():
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    q = sub.add_parser("next")
    q.add_argument("video", help="the folder of the video")
    a = ap.parse_args()
    show_next(Path(a.video).resolve())


if __name__ == "__main__":
    main()
