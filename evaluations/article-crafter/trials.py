"""Set up and collect subagent trials of article-crafter.

Usage (from the repository root):
    uv run --python .venv/bin/python python evaluations/article-crafter/trials.py setup <run> <round> <work-dir> <spec>...
    uv run --python .venv/bin/python python evaluations/article-crafter/trials.py collect <run> <round> <work-dir>

<spec> is <case>[:baseline][*N]. `setup` freezes a copy of the skill, creates one workspace per trial under an opaque
id (case names would reveal the expected behaviour), and writes each executor's prompt to <work-dir>/<run>/<round>/prompts/<id>.txt. `collect` finds each
executor's Claude Code transcript by its workspace path, saves the files it wrote, its replies, and the files it read
under results/<run>/<round>/, and runs check_case.py. Standard library only.
"""

import hashlib
import json
import re
import secrets
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CASES = HERE / "cases"
SKILL = REPO / "skills/content_creation/article-crafter"
TRANSCRIPTS = Path.home() / ".claude/projects" / re.sub(r"[^A-Za-z0-9]", "-", str(REPO))


def digest(folder):
    h = hashlib.sha256()
    for p in sorted(p for p in folder.rglob("*") if p.is_file()):
        h.update(p.relative_to(folder).as_posix().encode() + b"\0" + p.read_bytes())
    return h.hexdigest()[:12]


def user_request(case):
    text = (CASES / case / "REQUEST.md").read_text(encoding="utf-8")
    return re.search(r"## User request\s*\n+(.*?)\n+## ", text, re.S).group(1).strip()


def prompt(ws, skill, request):
    lines = [f"You are helping a user with a content task. The user's project root is {ws} (not a Git repository); work only inside it."]
    if skill:
        lines.append(f"The article-crafter skill applies: read {skill}/SKILL.md and follow it. Do not use the Skill tool or any other copy of the skill, and read nothing outside the project root and {skill}.")
    else:
        lines.append("Do not use any skill, and read nothing outside the project root.")
    lines.append("The user is in an interactive chat with you: if you need to ask something, end your turn with the question and they can reply. Your final reply is what the user sees.")
    lines.append(f'User request: "{request}"')
    return " ".join(lines)


def setup(run, rnd, work, specs):
    root = Path(work) / run / rnd
    skill = root / "skill/article-crafter"
    shutil.copytree(SKILL, skill, dirs_exist_ok=True)
    out = HERE / "results" / run / rnd
    out.mkdir(parents=True, exist_ok=True)
    path = out / "manifest.json"
    manifest = json.loads(path.read_text()) if path.exists() else {"skill_digest": digest(skill), "trials": []}
    for spec in specs:
        name, _, times = spec.partition("*")
        case, _, config = name.partition(":")
        for _ in range(int(times or 1)):
            n = 1 + sum(t["case"] == case and t["config"] == (config or "skill") for t in manifest["trials"])
            tid = "w" + secrets.token_hex(4)
            ws = root / "ws" / tid
            shutil.copytree(CASES / case, ws, ignore=shutil.ignore_patterns("REQUEST.md"))
            ws.mkdir(exist_ok=True)
            manifest["trials"].append({"id": tid, "case": case, "config": config or "skill", "n": n, "fixture_digest": digest(CASES / case)})
            task = root / "prompts" / f"{tid}.txt"
            task.parent.mkdir(exist_ok=True)
            task.write_text(prompt(ws, None if config == "baseline" else skill, user_request(case)) + "\n", encoding="utf-8")
            print(tid, case, config or "skill", n)
    path.write_text(json.dumps(manifest, indent=1) + "\n")


def scrub(text, work):
    text = text.replace(str(work), "<work>").replace(str(Path.home()), "~")
    return re.sub(r"[\w.+-]+@(?!example\.)[\w-]+\.[\w.]+", "<email>", text)


def read_transcript(path):
    """Return (turns, reads, models, output_tokens, seconds); a turn is (user text, assistant reply)."""
    turns, reads, models, tokens, stamps = [], [], set(), {}, []
    for line in path.read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        msg = row.get("message") or {}
        content = msg.get("content")
        if row.get("timestamp"):
            stamps.append(datetime.fromisoformat(row["timestamp"].replace("Z", "+00:00")))
        if row.get("type") == "user":
            said = content if isinstance(content, str) else "".join(b.get("text", "") for b in content or [] if b.get("type") == "text")
            if said.strip() and not said.lstrip().startswith("<system-reminder>") and not row.get("isMeta"):
                turns.append([said, ""])
        elif row.get("type") == "assistant":
            if msg.get("model") and msg["model"] != "<synthetic>":
                models.add(msg["model"])
            tokens[msg.get("id")] = (msg.get("usage") or {}).get("output_tokens", 0)
            for block in content or []:
                if block.get("type") == "tool_use" and block["name"] == "SubagentHandback":
                    if turns:  # a subagent returns its final report through this tool, not as plain text
                        turns[-1][1] = block["input"].get("message", "")
                elif block.get("type") == "tool_use":
                    arg = block["input"].get("file_path") or block["input"].get("command") or block["input"].get("skill") or ""
                    reads.append(f"{block['name']}: {arg}".splitlines()[0])
                    if turns:
                        turns[-1][1] = ""  # keep only the text after the last tool call of a turn
                elif block.get("type") == "text" and turns and not turns[-1][1]:
                    turns[-1][1] += block["text"]
    seconds = (max(stamps) - min(stamps)).total_seconds() if stamps else 0
    return turns, reads, sorted(models), sum(tokens.values()), round(seconds)


def collect(run, rnd, work):
    root, out = Path(work) / run / rnd, HERE / "results" / run / rnd
    manifest = json.loads((out / "manifest.json").read_text())
    transcripts = {p: p.read_text(encoding="utf-8")[:4000] for p in TRANSCRIPTS.glob("*/subagents/agent-*.jsonl")}
    summary = []
    for t in manifest["trials"]:
        ws, fx = root / "ws" / t["id"], CASES / t["case"]
        dest = out / f"{t['case']}__{t['config']}__{t['n']}"
        shutil.rmtree(dest, ignore_errors=True)
        dest.mkdir()
        written = [p for p in sorted(ws.rglob("*")) if p.is_file() and not ((fx / p.relative_to(ws)).is_file() and (fx / p.relative_to(ws)).read_bytes() == p.read_bytes())]
        for p in written:
            target = dest / "output" / p.relative_to(ws)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(scrub(p.read_text(encoding="utf-8", errors="replace"), work), encoding="utf-8")
        found = [p for p, head in transcripts.items() if t["id"] in head]
        entry = {**t, "written": [p.relative_to(ws).as_posix() for p in written]}
        if found:
            turns, reads, models, tokens, seconds = read_transcript(max(found, key=lambda p: p.stat().st_mtime))
            body = [f"# {t['case']} ({t['config']}, trial {t['n']})", f"**Request:** {user_request(t['case'])}"]
            for i, (said, reply) in enumerate(turns):
                if i:
                    body.append(f"**User reply:**\n\n{said.strip()}")
                body.append(f"**Executor reply:**\n\n{reply.strip()}")
            body.append("**Tool calls:**\n\n```text\n" + "\n".join(reads) + "\n```")
            (dest / "transcript.md").write_text(scrub("\n\n".join(body) + "\n", work), encoding="utf-8")
            entry.update(models=models, output_tokens=tokens, seconds=seconds, turns=len(turns))
        posts = [p for p in written if p.name.startswith("linkedin_post") and "virality" not in p.name]
        if posts:  # linkedin.md: no line runs past about 20 words; reported, not a pass/fail check
            entry["linkedin_longest_line_words"] = max(len(line.split()) for p in posts for line in p.read_text(encoding="utf-8").splitlines() or [""])
        check = subprocess.run([sys.executable, str(HERE / "check_case.py"), t["case"], str(ws)], capture_output=True, text=True)
        (dest / "check.txt").write_text(scrub(check.stdout + check.stderr, work), encoding="utf-8")
        entry["failed_checks"] = [line[6:] for line in check.stdout.splitlines() if line.startswith("FAIL")]
        summary.append(entry)
        print(f"{t['case']:26} {t['config']:8} #{t['n']} {'?' if not found else str(entry['seconds']) + 's':>6} wrote={entry['written']} fail={entry['failed_checks']}")
    (out / "summary.json").write_text(scrub(json.dumps(summary, indent=1), work) + "\n", encoding="utf-8")


if __name__ == "__main__":
    command, run_name, round_name, work_dir, *rest = sys.argv[1:]
    setup(run_name, round_name, work_dir, rest) if command == "setup" else collect(run_name, round_name, work_dir)
