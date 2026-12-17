# Bash fallback

Use when shell creation is useful and the standard helper is unavailable or unsuitable. For the standard layout, prefer the `uv run` command in step 5 of SKILL.md. Save any fallback program under the target project's `.temp/` and invoke that saved file; do not paste it into the terminal or substitute bare Python when uv is unavailable.

## Standard-layout compatibility

- Sections and modules get zero-padded numeric prefixes (`01-`); module numbering restarts inside each section. Chapters get plain slugs.
- Slugify: lowercase, non-alphanumeric → `-`, collapse repeats, trim.
- Every chapter gets the selected files, always including `learning.md`. Default: `learning.md`, `examples.md`, `practice.md`; add interview, recall, and writing files when relevant.
- Selected files carry the **same frontmatter key set** — see `templates.md`.
- `prev`/`next` follow plan order across module and section boundaries, not just within a module.
- Root gets `README.md`, a linked `PLAN.md` roadmap, and `progress.md`. Include goal and chapter completion checks and link only to selected files.
- Inspect existing files and preserve learner work. Make authorized targeted edits; ask only when replacement would exceed the request or discard work without authorization.

## Saved-script pattern

Save the following program as `PROJECT/.temp/scaffold-learning.sh`, review it, then run `bash PROJECT/.temp/scaffold-learning.sh`. Adapt its paths and content for the requested repository; it is an illustration of file creation, not a complete generator.

```bash
ROOT="python-senior-data-engineer"
CH="$ROOT/01-python-core/01-data-structures/builtin-collections"
mkdir -p "$CH"

write() {  # write <path> ; body on stdin ; refuses to clobber
  [ -e "$1" ] && { echo "skip (exists): $1"; cat >/dev/null; return; }
  cat > "$1"
}

write "$CH/learning.md" <<'EOF'
---
title: "Builtin Collections"
section: "Python Core"
module: "Data Structures"
chapter: "Builtin Collections"
position: "1 of 2"
profile: "technical"
tiers: ["Junior", "Senior"]
serves: "The coding screen's first fifteen minutes."
builds_on: []
enables: ["Complexity and Trade-offs"]
prev: ""
next: "Complexity and Trade-offs"
status: "todo"
tier_reached: "none"
tags: []
---

# Builtin Collections

> Python Core › Data Structures · chapter 1 of 2
>
> **Section arc:** Rebuild the fluency an interviewer assumes you never lost.
>
> **Module arc:** From what the builtins are to why CPython made them that way.
>
> **This chapter serves:** The coding screen's first fifteen minutes.

<!-- Write the chapter here, above the brief, as one flowing article that takes the reader from the first level in the brief to the last. The brief says what to cover and how deep; its levels and topics are not headings to fill. -->

## Brief

<!-- Chapter assignment from the plan. Adapt when scope changes, keeping the machine-readable plan and PLAN.md consistent. Preserve existing learner work. -->

**Purpose:** Interviewers open with collections because the answers reveal whether you think about memory or only about syntax.

**Depth required:** Far enough to explain the CPython layout and benchmark a claim.

**Completion check:** Choose collections for an unfamiliar lookup task, implement it, and explain time and memory trade-offs.

**Topics to cover:**

1. **Dictionaries** — hashing, collision handling, insertion order
2. **Lists and arrays** — over-allocation, amortised append

**Levels to reach:**

1. **Junior** — You use it correctly when someone tells you to. *In this chapter:* Pick the right collection for a stated requirement.

## My notes

<!-- Your own notes, questions, and reminders. Whoever writes the chapter keeps this section as it is. -->

## Sources

<!-- Links you actually read. -->
EOF
```

The following illustrates slot rendering only; it is not a complete generator. Create full files with metadata, briefs, and navigation before using this output. Do not append these examples to existing learner files. Slots and counts are in `templates.md`:

```bash
slots() {  # slots <item> <count> <slot>...
  item="$1"; count="$2"; shift 2
  for i in $(seq 1 "$count"); do
    printf '\n## %s %d\n\n' "$item" "$i"
    for s in "$@"; do printf '**%s:**\n\n' "$s"; done
  done
}

slots Example 2 Source "Why it works" "What to take from it" "My annotation"
slots Task 2 Task Tier "What done looks like" "What I actually did" "What broke"
```

Verify at the end that no chapter is short a selected file (adjust the list to the plan):

```bash
find "$ROOT" -mindepth 3 -maxdepth 3 -type d | while read -r d; do
  for f in learning examples practice; do
    [ -e "$d/$f.md" ] || echo "MISSING $f.md: $d"
  done
done
```
