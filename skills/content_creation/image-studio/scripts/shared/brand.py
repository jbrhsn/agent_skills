"""Finds the brand/ folder of a project and brings it into new work. Shared by all flows; standard library only."""
import html
import json
import os
import re
import shutil
from pathlib import Path


class NoBrand(Exception):
    pass


def find(folder, wanted=None):
    """brand.css of the project: brand/ beside the work or in a folder above it. `none` switches it off; a folder names another one."""
    if wanted == "none":
        return None
    if wanted:
        p = Path(wanted)
        p = (p if p.suffix == ".css" else p / "brand.css").resolve()
        if not p.is_file():
            raise NoBrand(f"{p} does not exist. Give the folder that holds brand.css, or --brand none.")
        return p
    folder = Path(folder).resolve()
    for d in [folder, *folder.parents][:5]:
        if (d / "brand/brand.css").is_file():
            return d / "brand/brand.css"
        if d == Path.home() or (d / ".git").exists():
            break
    return None


def tell(css, say):
    say(f"BRAND   {css.parent} is used.")
    if (css.parent / "DESIGN.md").is_file():
        say(f"        Read {css.parent / 'DESIGN.md'} before you choose a look. Keep what it calls fixed; layout, drawings and idea stay free.")
    say("        No brand here: --brand none.")


def link(page, css, folder, say):
    """Link the brand in a new page and say what it asks for."""
    ref = html.escape(Path(os.path.relpath(css, Path(folder).resolve())).as_posix())
    tell(css, say)
    say("        It is linked: colours and fonts by name, such as var(--brand), var(--ground), var(--font-display).")
    return page.replace("<style>", f'<link rel="stylesheet" href="{ref}">\n<style>', 1)


def values(css):
    """(colours, {display, body}) of brand.json."""
    f = css.parent / "brand.json"
    if not f.is_file():
        raise NoBrand(f"{css.parent} has no brand.json. Run bk.py make --brand {css.parent}, or use --brand none.")
    b = json.loads(f.read_text(encoding="utf-8"))
    return b["colors"], {k: b["fonts"][k]["family"] for k in ("display", "body") if k in b["fonts"]}


def font_file(css, family):
    """The brand's own file of a typeface, with its Latin letters; None if there is none."""
    slug = re.sub(r"[^a-z0-9]+", "-", family.lower()).strip("-")
    found = [f for f in sorted((css.parent / "fonts").glob(f"{slug}*.woff2")) if "italic" not in f.name and "-ext-" not in f.name]
    return next((f for f in found if "-latin-" in f.name), found[0] if found else None)


def bring_font(css, family, folder):
    """Copy that file to font_name.woff2 in a folder of pictures, where the carousel looks for typefaces of its own."""
    f = font_file(css, family)
    if f:
        shutil.copy2(f, Path(folder) / f"font_{re.sub(r'[^a-z0-9]+', '_', family.lower()).strip('_')}.woff2")
    return f
