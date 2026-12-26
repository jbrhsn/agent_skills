"""Shared utilities and constants for agent_skills sync scripts."""

from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import os
import re
import shutil
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent

EXCLUSIONS = {
    ".temp",
    ".venv",
    "__pycache__",
    "*.pyc",
    ".pytest_cache",
    "node_modules",
    ".DS_Store",
    ".git",
    "*.egg-info",
    "dist",
    "build",
}

SKILL_MANIFEST_NAME = ".agent_skills_skills_manifest.json"
STAGING_PREFIX = ".agent_skills_tmp_"


def file_hash(path: Path) -> str:
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(path, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def is_excluded(path: Path) -> bool:
    """Check if any path component matches EXCLUSIONS."""
    return any(
        any(fnmatch.fnmatch(part, pattern) for pattern in EXCLUSIONS)
        for part in path.parts
    )


def get_dest(env_var: str, default_relpath: str) -> Path:
    """Get destination directory, respecting environment variable overrides."""
    val = os.environ.get(env_var)
    return Path(val).expanduser() if val else Path.home() / default_relpath


def discover_skills() -> list[Path]:
    """Find all skill directories containing a SKILL.md file, sorted by name."""
    skills = sorted((p.parent for p in (REPO_ROOT / "skills").glob("**/SKILL.md")), key=lambda p: p.name)
    names = [skill.name for skill in skills]
    duplicates = sorted({name for name in names if names.count(name) > 1})
    if duplicates:
        raise ValueError(f"Duplicate flattened skill name(s): {', '.join(duplicates)}")
    return skills


def frontmatter_problems(skill: Path) -> list[str]:
    """Check the frontmatter limits every platform enforces (WRITING_GUIDE.md, hard constraints)."""
    match = re.match(r"---\n(.*?)\n---\n", (skill / "SKILL.md").read_text(encoding="utf-8"), re.S)
    if not match:
        return ["SKILL.md has no frontmatter"]
    fields = dict(re.findall(r"^(name|description):[ \t]*(.*)$", match[1], re.M))
    name, description = (fields.get(k, "").strip().strip("\"'") for k in ("name", "description"))
    problems = []
    if name != skill.name:
        problems.append(f"name is '{name}', but the folder is '{skill.name}'")
    if not re.fullmatch(r"[a-z0-9-]{1,64}", name) or "anthropic" in name or "claude" in name:
        problems.append("name must be 1-64 characters of a-z 0-9 - without 'anthropic' or 'claude'")
    if not 1 <= len(description) <= 1024:
        problems.append(f"description is {len(description)} characters; the limit is 1-1024, on one line")
    if re.search(r"</?[A-Za-z]", description):
        problems.append("description contains an XML tag")
    return problems


def read_skill_manifest(dest_dir: Path) -> set[str]:
    """Return skill folders this sync previously installed, or an empty set."""
    manifest = dest_dir / SKILL_MANIFEST_NAME
    try:
        payload = json.loads(manifest.read_text()) if manifest.is_file() else {}
    except (json.JSONDecodeError, OSError):
        return set()
    folders = payload.get("folders", [])
    return {name for name in folders if isinstance(name, str) and Path(name).name == name}


def write_skill_manifest(dest_dir: Path, folders: set[str]) -> None:
    """Record only the folders owned by this skill sync for safe later pruning."""
    payload = {
        "version": 1,
        "note": "Written by agent_skills sync. Lists skill folders it owns.",
        "folders": sorted(folders),
    }
    (dest_dir / SKILL_MANIFEST_NAME).write_text(json.dumps(payload, indent=2) + "\n")


def prune_stale_skills(dest_dir: Path, keep: set[str], dry_run: bool = False) -> list[str]:
    """Remove only manifest-owned skill folders that no longer exist in source."""
    stale = sorted(name for name in read_skill_manifest(dest_dir) - keep if (dest_dir / name).is_dir())
    if not dry_run:
        for name in stale:
            shutil.rmtree(dest_dir / name)
    return stale


def skill_files(folder: Path) -> dict[Path, str]:
    """Map each synced file, relative to the skill folder, to its checksum."""
    return {
        rel: file_hash(f)
        for f in folder.rglob("*")
        if f.is_file() and not is_excluded(rel := f.relative_to(folder))
    }


def install_skill(src: Path, dest: Path) -> None:
    """Copy beside the old version first, so a failed copy never leaves the skill missing."""
    staged = dest.with_name(STAGING_PREFIX + dest.name)
    shutil.rmtree(staged, ignore_errors=True)
    try:
        shutil.copytree(src, staged, ignore=shutil.ignore_patterns(*EXCLUSIONS))
        if dest.exists():
            shutil.rmtree(dest)
        staged.rename(dest)
    finally:
        shutil.rmtree(staged, ignore_errors=True)


def verify_skills(
    target_name: str,
    dest_dir: Path,
    skills_filter: list[str] | None = None,
) -> int:
    """Verify canonical skill parity without rejecting unrelated installed skills.

    When *skills_filter* is given, only those skills are checked; stale-manifest
    detection is skipped because a partial sync never rewrites the manifest.
    """
    label = f"{target_name} skills" + (f" ({', '.join(skills_filter)})" if skills_filter else "")
    print(f"\n🔎 Verifying {label} parity...")
    skills = discover_skills()

    if skills_filter:
        skills = [s for s in skills if s.name in skills_filter]
    else:
        source_names = {s.name for s in skills}
        stale_managed = read_skill_manifest(dest_dir) - source_names
        if stale_managed:
            print(f"\n✗ {target_name} skills verification failed:")
            print(f"  - Stale manifest-owned skill directories: {', '.join(sorted(stale_managed))}")
            return 1

    failures = []
    for src in skills:
        name = src.name
        dest = dest_dir / name
        if not dest.exists():
            failures.append(f"{name}: missing in destination")
            continue

        src_files, dest_files = skill_files(src), skill_files(dest)

        missing = set(src_files.keys()) - set(dest_files.keys())
        extra = set(dest_files.keys()) - set(src_files.keys())
        mismatches = {
            rel for rel in set(src_files.keys()) & set(dest_files.keys())
            if src_files[rel] != dest_files[rel]
        }

        errors = []
        if missing:
            errors.append(f"missing files: {sorted(str(f) for f in missing)}")
        if extra:
            errors.append(f"extra files: {sorted(str(f) for f in extra)}")
        if mismatches:
            errors.append(f"checksum mismatches: {sorted(str(f) for f in mismatches)}")

        if errors:
            failures.append(f"{name}: " + "; ".join(errors))
        else:
            print(f"✓ {name} ({len(src_files)} files, SHA256 verified)")

    if failures:
        print(f"\n✗ {label} verification failed:")
        for line in failures:
            print(f"  - {line}")
        return 1

    print(f"✅ All {len(skills)} {label} verified (100% parity)")
    return 0


def sync_skills(
    target_name: str,
    dest_dir: Path,
    dry_run: bool = False,
    verify: bool = False,
    skills_filter: list[str] | None = None,
    adopt: bool = False,
) -> int:
    """Sync skills to *dest_dir*, copying only those that changed.

    When *skills_filter* is given (a list of flattened skill names), only those
    skills are synced.  Unknown names produce an error and exit non-zero before
    touching the filesystem.  Stale-skill pruning is suppressed in filtered mode,
    and the manifest only gains the skills that were installed.

    A folder with the name of one of our skills that this sync did not install
    belongs to the user: it is left alone unless *adopt* is given.
    """
    all_skills = discover_skills()
    all_names = {s.name for s in all_skills}

    if skills_filter:
        unknown = sorted(set(skills_filter) - all_names)
        if unknown:
            print(f"✗ Unknown skill(s): {', '.join(unknown)}")
            print(f"  Available: {', '.join(sorted(all_names))}")
            return 1
        skills = [s for s in all_skills if s.name in skills_filter]
        filtered = True
    else:
        skills = all_skills
        filtered = False

    broken = {s.name: p for s in skills if (p := frontmatter_problems(s))}
    if broken:
        for name, problems in broken.items():
            print(f"✗ {name}: {'; '.join(problems)}")
        print("Nothing was synced. Fix the SKILL.md frontmatter first.")
        return 1

    filter_label = f" (filter: {', '.join(skills_filter)})" if filtered else ""
    print(f"🔄 Syncing {target_name} skills{filter_label}...")
    print(f"  Source:      {REPO_ROOT}")
    print(f"  Destination: {dest_dir}\n")

    if dry_run:
        print("🔍 DRY RUN MODE (no files will be modified)\n")

    if not dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)
    owned = read_skill_manifest(dest_dir)
    installed: set[str] = set()
    synced, unchanged, skipped = 0, 0, 0
    for src in skills:
        name = src.name
        dest = dest_dir / name
        try:
            new = skill_files(src)
            old = skill_files(dest) if dest.is_dir() else None
            if new == old:
                print(f"= {name} (unchanged)")
                installed.add(name)
                unchanged += 1
                continue
            if old is not None and name not in owned and not adopt:
                print(f"✗ {name}: {dest} was not installed by this sync and differs, so it is left alone. "
                      "Move it away, or replace it with --adopt.")
                skipped += 1
                continue
            if old is None:
                what = f"new, {len(new)} files"
            else:
                added, removed = len(new.keys() - old.keys()), len(old.keys() - new.keys())
                edited = sum(new[f] != old[f] for f in new.keys() & old.keys())
                what = f"{edited} changed, {added} added, {removed} removed"
            if not dry_run:
                install_skill(src, dest)
            print(f"{'→ Would sync:' if dry_run else '✓'} {name} ({what})")
            installed.add(name)
            synced += 1
        except Exception as e:
            print(f"✗ {name}: {e}")
            skipped += 1

    if not filtered:
        for stale in prune_stale_skills(dest_dir, all_names, dry_run):
            action = "Would remove" if dry_run else "🗑  Removed"
            print(f"→ {action} (no longer synced): {stale}")

    if not dry_run and installed:
        # Everything recorded here was installed by us, so a partial or failed run may add names but never drops one.
        write_skill_manifest(dest_dir, installed | (owned if filtered or skipped else set()))

    if dry_run:
        mode_str = "🔍 DRY RUN: No files were modified"
    else:
        mode_str = "⚠ Finished, but some skills were skipped (see above)" if skipped else "✅ Sync complete!"
    print(f"\n{mode_str}\n  {'Would sync' if dry_run else 'Synced'}: {synced} skills\n  Unchanged: {unchanged} skills\n  Skipped: {skipped} skills\n")
    print(f"📍 {target_name} skills: {dest_dir}")
    installed_count = sum((dest_dir / name).is_dir() for name in all_names)
    total_count = len(all_skills)
    print(f"   Installed: {installed_count}/{total_count} skills")

    if skipped:
        return 1
    if verify and not dry_run:
        return verify_skills(target_name, dest_dir, skills_filter=skills_filter if filtered else None)
    return 0


def parse_args(description: str) -> argparse.Namespace:
    """Parse common CLI arguments for sync scripts."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--dry-run", action="store_true", help="Preview without modifying files")
    parser.add_argument("--verify", action="store_true", help="Verify checksum and file parity after syncing")
    parser.add_argument(
        "--skills",
        default="",
        metavar="NAMES",
        help="Comma-separated skill names to sync (default: all). "
             "Unknown names are an error. Nothing is pruned when this flag is used.",
    )
    parser.add_argument(
        "--adopt",
        action="store_true",
        help="Replace a same-named skill folder that this sync did not install",
    )
    return parser.parse_args()


# Backward compatibility alias
parse_dry_run_args = parse_args
