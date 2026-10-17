"""Read-only checks for local Markdown links and an optional unit dependency index."""

import argparse
from graphlib import CycleError, TopologicalSorter
import json
from pathlib import Path
import re
import sys
import unicodedata
from urllib.parse import unquote, urlsplit


def prose(text):
    """Remove fenced code so examples do not become links or headings."""
    lines = []
    fence = None
    for line in text.splitlines():
        marker = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", line)
        if fence:
            if marker and marker[1][0] == fence[0] and len(marker[1]) >= len(fence) and not marker[2].strip():
                fence = None
        elif marker:
            fence = marker[1]
        else:
            lines.append(line)
    return "\n".join(lines)


def inline_links(text):
    """Extract inline destinations, including balanced parentheses and angle paths."""
    for match in re.finditer(r"!?\[[^\]\n]*\]\(\s*", text):
        start = match.end()
        if start < len(text) and text[start] == "<":
            end = text.find(">", start + 1)
            if end != -1:
                yield text[start + 1:end]
            continue
        depth = 0
        end = start
        while end < len(text):
            char = text[end]
            if char == "\\":
                end += 2
                continue
            if char == "(":
                depth += 1
            elif char == ")":
                if depth == 0:
                    break
                depth -= 1
            elif char.isspace() and depth == 0:
                break
            end += 1
        if end < len(text):
            yield re.sub(r"\\(.)", r"\1", text[start:end])


def heading_anchors(text):
    anchors = set()
    for match in re.finditer(r"^ {0,3}#{1,6}\s+(.+?)\s*#*\s*$", text, re.M):
        heading = re.sub(r"\[([^\]]+)\]\([^)]*\)", r"\1", match[1])
        heading = re.sub(r"<[^>]*>", "", heading).lower()
        slug = "".join(c for c in heading if c in " -_" or unicodedata.category(c)[0] in "LN").replace(" ", "-")
        candidate = slug
        suffix = 0
        while candidate in anchors:
            suffix += 1
            candidate = f"{slug}-{suffix}"
        anchors.add(candidate)
    return anchors


def check_graph(path):
    payload = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(payload, dict) or set(payload) != {"units"} or not isinstance(payload["units"], list) or not payload["units"]:
        raise ValueError(f"{path}: expected an object with only a nonempty units list")
    errors, documents, graph = [], set(), {}
    for unit in payload["units"]:
        if not isinstance(unit, dict) or set(unit) != {"id", "document", "depends_on"}:
            raise ValueError(f"{path}: each unit needs exactly id, document, depends_on")
        if any(not isinstance(unit[key], str) or not unit[key].strip() for key in ("id", "document")):
            raise ValueError(f"{path}: id and document must be nonempty strings")
        if Path(unit["document"]).is_absolute():
            raise ValueError(f"{path}: document must be relative to the index")
        dependencies = unit["depends_on"]
        if not isinstance(dependencies, list) or any(not isinstance(d, str) or not d.strip() for d in dependencies):
            raise ValueError(f"{path}: {unit['id']}: depends_on must be a list of nonempty strings")
        identity = unit["id"]
        if identity in graph:
            errors.append(f"{path}: duplicate unit ID {identity}")
        graph[identity] = dependencies
        document = (path.parent / unit["document"]).resolve()
        if not document.is_file():
            errors.append(f"{path}: {identity}: missing document {document}")
        elif document.suffix.lower() == ".md":
            documents.add(document)
    for identity, dependencies in graph.items():
        for dependency in dependencies:
            if dependency not in graph:
                errors.append(f"{path}: {identity}: unknown dependency {dependency}")
    try:
        tuple(TopologicalSorter(graph).static_order())
    except CycleError as error:
        errors.append(f"{path}: dependency cycle: {' -> '.join(error.args[1])}")
    return documents, errors


def validate(paths, graph_path=None):
    documents, errors = set(), []
    for path in paths:
        if path.is_dir():
            found = set(path.rglob("*.md"))
            if not found:
                raise ValueError(f"{path}: no Markdown files found")
            documents.update(p.resolve() for p in found)
        elif path.is_file() and path.suffix.lower() == ".md":
            documents.add(path.resolve())
        else:
            raise ValueError(f"{path}: expected a Markdown file or directory")
    if graph_path:
        graph_documents, graph_errors = check_graph(graph_path)
        documents.update(graph_documents)
        errors.extend(graph_errors)
    cache = {}

    def read(path):
        if path not in cache:
            cache[path] = prose(path.read_text(encoding="utf-8"))
        return cache[path]

    checked = 0
    for document in sorted(documents):
        for target in inline_links(read(document)):
            parsed = urlsplit(target)
            if parsed.scheme or parsed.netloc:
                continue
            checked += 1
            destination = (document.parent / unquote(parsed.path)).resolve() if parsed.path else document
            if not destination.exists():
                errors.append(f"{document}: missing link target {target}")
            elif parsed.fragment and (not destination.is_file() or destination.suffix.lower() != ".md"):
                errors.append(f"{document}: cannot check non-Markdown fragment {target}")
            elif parsed.fragment and unquote(parsed.fragment) not in heading_anchors(read(destination)):
                errors.append(f"{document}: missing heading fragment {target}")
    return len(documents), checked, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths", nargs="*", type=Path)
    parser.add_argument("--graph", type=Path, help="Optional explicit JSON unit dependency index")
    parser.add_argument("--dry-run", action="store_true", help="Run checks only (all modes are read-only)")
    args = parser.parse_args()
    if not args.paths and not args.graph:
        parser.error("provide a Markdown file/directory or --graph")
    try:
        documents, links, errors = validate(args.paths, args.graph)
    except (OSError, UnicodeError, ValueError) as error:
        print(f"INPUT ERROR: {error}", file=sys.stderr)
        return 2
    for error in errors:
        print(f"FAIL: {error}")
    print(f"{'FAIL' if errors else 'PASS'}: {documents} Markdown files, {links} local links; {len(errors)} defects")
    print("Scope: inline local links/ATX headings and supplied graph only; semantic coverage and unsupported Markdown syntax are not checked.")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
