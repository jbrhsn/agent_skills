#!/usr/bin/env python3
# /// script
# requires-python = ">=3.11"
# ///
"""Scaffold a lean, production-ready project. Details: references/scaffolding.md.

Examples:
  uv run scripts/scaffold.py python-ai my-agent --llm anthropic
  uv run scripts/scaffold.py node-api notes-api
  uv run scripts/scaffold.py react my-web --flavor vite
  uv run scripts/scaffold.py dapp my-dapp --web next
  uv run scripts/scaffold.py rust ledger-api --kind api
  uv run scripts/scaffold.py react web --flavor vite --dir development   # inside an existing repo

Inside an existing git repository the project becomes a folder of that repository: no
nested `git init`, and no CI or hook files, because GitHub and prek only read those at the
repository root. The script prints what to add at the root instead.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
from collections.abc import Callable
from contextlib import suppress
from dataclasses import dataclass
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "assets"
EXTRAS = ("docker", "ci", "hooks")
LLM_SDK = {"anthropic": "anthropic", "openai": "openai"}
RUST_DEFAULT = "1.100"  # used when rustc is missing (dry runs); otherwise the installed major.minor
# `cargo add` arguments per --kind: only the features the template uses.
RUST_DEPS = {
    "api": (
        ("axum", "thiserror", "tracing"),
        ("tokio", "--features", "macros,rt-multi-thread,net,signal"),
        ("serde", "--features", "derive"),
        ("tracing-subscriber", "--features", "env-filter,json"),
        ("tower-http", "--features", "trace"),
        ("--dev", "serde_json"),
        ("--dev", "tower", "--features", "util"),
    ),
    "cli": (("anyhow",), ("clap", "--features", "derive")),
}
INSTALL_HINTS = {
    "uv": "https://docs.astral.sh/uv/getting-started/installation/",
    "node": "https://nodejs.org (current LTS)",
    "pnpm": "https://pnpm.io/installation",
    "forge": "https://getfoundry.sh (curl -L https://foundry.paradigm.xyz | bash && foundryup)",
    "cargo": "https://rustup.rs (installs rustup, cargo and the stable toolchain)",
    "git": "https://git-scm.com/downloads",
    "prek": "uv tool install prek  (or brew install prek)",
}


@dataclass
class Project:
    """A directory being scaffolded, plus the placeholder values for its templates."""

    root: Path
    values: dict[str, str]
    extras: set[str]
    dry_run: bool
    in_repo: bool = False  # target sits inside an existing git work tree

    @property
    def name(self) -> str:
        return self.values["__NAME__"]

    def run(self, *cmd: str, cwd: Path | None = None) -> None:
        where = cwd or self.root
        print(f"$ {' '.join(cmd)}   [{where}]", flush=True)
        if not self.dry_run:
            subprocess.run(cmd, cwd=where, check=True)

    def copy(self, template: str, dest: Path | None = None) -> None:
        """Copy assets/<template> (a file or folder) into `dest`, filling placeholders.

        Path parts starting with `dot_` become dotfiles; `__PKG__` etc. are replaced in
        file contents and paths.
        """
        src = ASSETS / template
        dest = dest or self.root
        files = [src] if src.is_file() else sorted(p for p in src.rglob("*") if p.is_file())
        for path in files:
            rel = Path(src.name) if src.is_file() else path.relative_to(src)
            self.write(dest / self._render_path(rel), path.read_bytes())

    def copy_as(self, template: str, target: Path) -> None:
        self.write(target, (ASSETS / template).read_bytes())

    def write(self, target: Path, data: bytes) -> None:
        print(f"+ {target}", flush=True)
        if self.dry_run:
            return
        with suppress(UnicodeDecodeError):  # binary files are copied as-is
            data = self.render(data.decode()).encode()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(data)

    def copy_extras(self, stack: str, dest: Path | None = None) -> None:
        for extra in EXTRAS:
            if extra in self.extras and (ASSETS / stack / extra).exists():
                self.copy(f"{stack}/{extra}", dest)

    def render(self, text: str) -> str:
        for key, value in self.values.items():
            text = text.replace(key, value)
        return text

    def _render_path(self, rel: Path) -> Path:
        parts = ["." + p.removeprefix("dot_") if p.startswith("dot_") else p for p in rel.parts]
        return Path(self.render("/".join(parts)))

    def edit(self, rel: str, change: Callable[[str], str]) -> None:
        path = self.root / rel
        print(f"~ {path}", flush=True)
        if not self.dry_run:
            path.write_text(change(path.read_text() if path.exists() else ""))

    def remove(self, *rels: str) -> None:
        for rel in rels:
            path = self.root / rel
            if self.dry_run or not path.exists():
                continue
            print(f"- {path}", flush=True)
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()

    def scripts(self, **scripts: str) -> None:
        self.run("pnpm", "pkg", "set", *(f"scripts.{k}={v}" for k, v in scripts.items()))

    def check(self, *scripts: str) -> None:
        self.run("pnpm", "exec", "biome", "check", "--write", ".")
        for script in scripts:
            self.run("pnpm", "run", script)


# ---------------------------------------------------------------- helpers


def need(*tools: str) -> None:
    missing = [t for t in tools if shutil.which(t) is None]
    if missing:
        hints = "\n".join(f"  {t}: {INSTALL_HINTS.get(t, '')}" for t in missing)
        sys.exit(f"Missing required tools:\n{hints}")


def inside_git_repo(target: Path) -> bool:
    """True when the nearest existing folder above `target` belongs to a git work tree."""
    probe = target.parent
    while not probe.exists() and probe != probe.parent:
        probe = probe.parent
    try:
        result = subprocess.run(
            ["git", "-C", str(probe), "rev-parse", "--is-inside-work-tree"], capture_output=True, text=True, check=False
        )
    except OSError:  # git missing: need() reports it later
        return False
    return result.returncode == 0 and result.stdout.strip() == "true"


def rust_version() -> str:
    """The installed compiler's major.minor (pinned in rust-toolchain.toml and the Docker image)."""
    try:
        out = subprocess.run(["rustc", "--version"], capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return RUST_DEFAULT
    match = re.search(r"(\d+\.\d+)\.\d+", out)
    return match.group(1) if match else RUST_DEFAULT


def install_prek(p: Project) -> None:
    """prek is not a project dependency here (no package.json or pyproject), so use the global one."""
    if shutil.which("prek"):
        p.run("prek", "install")
    else:
        print(f"! prek not found; install it ({INSTALL_HINTS['prek']}) and run `prek install`.")


def ensure_line(text: str, line: str) -> str:
    return text if line in text.splitlines() else text.rstrip("\n") + f"\n{line}\n"


def pnpm_guard(p: Project) -> None:
    """Supply-chain guard: never resolve package versions published less than 24h ago."""
    line = "minimumReleaseAge: 1440"
    p.edit("pnpm-workspace.yaml", lambda t: t if "minimumReleaseAge" in t else ensure_line(t, line))


def pin_pnpm(p: Project) -> None:
    """Record the pnpm version in package.json (read by CI's pnpm/action-setup and the Dockerfiles)."""
    if not p.dry_run:
        version = subprocess.run(["pnpm", "--version"], capture_output=True, text=True, check=True).stdout.strip()
        p.run("pnpm", "pkg", "set", f"packageManager=pnpm@{version}")


def loosen_exact_pins(p: Project) -> None:
    """Generators pin the newest exact versions (often hours old). Use caret ranges so the
    release-age guard can resolve the newest mature version; the lockfile still pins exactly."""
    exact = re.compile(r"^(\d+)\.\d+\.\d+$")

    def change(text: str) -> str:
        pkg = json.loads(text)
        for group in ("dependencies", "devDependencies"):
            for name, spec in pkg.get(group, {}).items():
                if m := exact.match(spec):
                    pkg[group][name] = f"^{m.group(1)}"
        return json.dumps(pkg, indent=2) + "\n"

    p.edit("package.json", change)


def drop_template_linters(p: Project) -> None:
    """Remove the linter a template generator ships (ESLint or oxlint); Biome replaces it."""
    if p.dry_run:
        return
    dev = json.loads((p.root / "package.json").read_text()).get("devDependencies", {})
    if deps := [d for d in dev if re.search(r"eslint|oxlint|^globals$", d)]:
        p.run("pnpm", "remove", *deps)
    p.remove("eslint.config.js", "eslint.config.mjs", ".oxlintrc.json")


# ---------------------------------------------------------------- stacks


def python_ai(p: Project, args: argparse.Namespace) -> None:
    need("uv", "git")
    pkg_dir = p.root / "src" / p.values["__PKG__"]
    vcs = ("--vcs", "none") if p.in_repo else ()
    p.run("uv", "init", "--package", "--python", args.python, *vcs, p.name, cwd=p.root.parent)
    p.run("uv", "add", "fastapi[standard]", "pydantic-settings", LLM_SDK[args.llm])
    p.run("uv", "add", "--dev", "ruff", "pyright[nodejs]", "pytest", *(["prek"] if "hooks" in p.extras else []))
    p.copy("python-ai/base")
    p.copy_as(f"python-ai/llm/{args.llm}.py", pkg_dir / "llm.py")
    p.copy_as(f"python-ai/llm/{args.llm}.env.example", p.root / ".env.example")
    tools = p.render((ASSETS / "python-ai/pyproject-tools.toml").read_text())
    entry = f'= "{p.values["__PKG__"]}.main:run"'
    p.edit("pyproject.toml", lambda t: re.sub(r'= "[\w.]+:main"', entry, t).rstrip("\n") + "\n\n" + tools)
    p.edit(".gitignore", lambda t: ensure_line(ensure_line(t, ".venv"), ".env"))  # `--vcs none` writes no .gitignore
    p.copy_extras("python-ai")
    p.run("uv", "run", "ruff", "format")
    p.run("uv", "run", "ruff", "check", "--fix")
    if "hooks" in p.extras:
        p.run("uv", "run", "prek", "install")
    p.run("uv", "run", "pyright")
    p.run("uv", "run", "pytest", "-q")


def node_api(p: Project, _: argparse.Namespace) -> None:
    need("node", "pnpm", "git")
    if not p.dry_run:
        p.root.mkdir(parents=True)
    if not p.in_repo:
        p.run("git", "init", "-q")
    p.copy("node-api/base")  # includes pnpm-workspace.yaml with the release-age guard
    p.run("pnpm", "add", "hono", "@hono/node-server", "zod", "@hono/zod-validator")
    hooks = ["@j178/prek"] if "hooks" in p.extras else []
    p.run("pnpm", "add", "-D", "typescript", "@types/node", "@biomejs/biome", "vitest", *hooks)
    pin_pnpm(p)
    p.copy_extras("node-api")
    if hooks:
        p.scripts(prepare="prek install")
        p.run("pnpm", "exec", "prek", "install")
    p.check("lint", "typecheck", "test")


def react(
    p: Project, args: argparse.Namespace, *, nested: bool = False, deps: tuple[str, ...] = (), dev: tuple[str, ...] = ()
) -> None:
    """Vite SPA or Next.js app. `nested`: inside a dApp repo, so no git/CI/hooks of its own."""
    need("node", "pnpm", "git")
    hooks = "hooks" in p.extras and not nested
    dev = (
        "@biomejs/biome", "vitest", "jsdom", "@testing-library/react", "@testing-library/jest-dom",
        "@testing-library/user-event", *(["@j178/prek"] if hooks else []), *dev,
    )  # fmt: skip
    if args.flavor == "vite":
        create = ("pnpm", "create", "vite@latest", p.root.name, "--template", "react-ts", "--no-interactive")
        p.run(*create, cwd=p.root.parent)
        drop_template_linters(p)
        p.remove("src/App.css", "src/assets", "public/icons.svg")
        dev = ("tailwindcss", "@tailwindcss/vite", *dev)
        typecheck = "tsc -b"
    else:
        p.run(
            "pnpm", "create", "next-app@latest", p.root.name, "--ts", "--tailwind", "--biome", "--app", "--src-dir",
            "--import-alias", "@/*", "--use-pnpm", "--react-compiler", "--disable-git", "--skip-install", "--yes",
            cwd=p.root.parent,
        )  # fmt: skip
        loosen_exact_pins(p)
        dev = ("@vitejs/plugin-react", "@types/node", *dev)  # generator pins an old @types/node
        typecheck = "next typegen && tsc --noEmit"
    pnpm_guard(p)  # before the first install, so every resolved version is at least a day old
    p.run("pnpm", "install")
    if deps:
        p.run("pnpm", "add", *deps)
    p.run("pnpm", "add", "-D", *dev)
    p.copy(f"react/{args.flavor}/base")
    p.copy("react/shared")
    p.edit(".gitignore", lambda t: ensure_line(t, ".env"))
    p.scripts(lint="biome check .", format="biome check --write .", typecheck=typecheck, test="vitest run")
    pin_pnpm(p)
    if "docker" in p.extras:
        p.copy(f"react/{args.flavor}/docker")
    if not nested:
        if not p.in_repo:
            p.run("git", "init", "-q")
        if "ci" in p.extras:
            p.copy("react/ci")
        if hooks:
            p.copy("react/hooks")
            p.scripts(prepare="prek install")
            p.run("pnpm", "exec", "prek", "install")
    p.check("lint", "typecheck", "test")


def dapp(p: Project, args: argparse.Namespace) -> None:
    has_web = args.web != "none"
    need("forge", "git", *(["node", "pnpm"] if has_web else []))
    if not p.dry_run:
        p.root.mkdir(parents=True)
    if not p.in_repo:
        p.run("git", "init", "-q")  # forge install needs a repo for its submodules
    contracts = p.root / "contracts"
    # Contracts live in a subfolder of one repo: init without a nested git repo, then
    # install dependencies as submodules registered in the root repo.
    p.run("forge", "init", "contracts", "--no-git")
    p.remove("contracts/lib/forge-std", "contracts/README.md")
    p.run("forge", "install", "foundry-rs/forge-std", "OpenZeppelin/openzeppelin-contracts", cwd=contracts)
    p.copy("dapp/contracts", contracts)
    p.copy("dapp/root")
    variant = "web" if has_web else "contracts"
    for extra in ("ci", "hooks"):
        if extra in p.extras:
            p.copy(f"dapp/{extra}/{variant}")
    for cmd in (["fmt"], ["build", "--sizes"], ["test"]):
        p.run("forge", *cmd, cwd=contracts)
    if has_web:
        web = Project(p.root / "web", {**p.values, "__NAME__": f"{p.name}-web"}, p.extras, p.dry_run, p.in_repo)
        web_deps = ("wagmi", "viem", "@tanstack/react-query")
        web_dev = ("@wagmi/cli", *(["@j178/prek"] if "hooks" in p.extras else []))
        react(web, argparse.Namespace(flavor=args.web), nested=True, deps=web_deps, dev=web_dev)
        web.copy(f"dapp/web-{args.web}")
        web.scripts(generate="wagmi generate")
        web.run("pnpm", "run", "generate")
        web.check("lint", "typecheck", "test")
        if "hooks" in p.extras:
            web.scripts(prepare="cd .. && prek install")
            web.run("pnpm", "run", "prepare")
    elif "hooks" in p.extras:
        install_prek(p)


def rust(p: Project, args: argparse.Namespace) -> None:
    need("cargo", "git")
    if args.kind == "cli":
        p.extras.discard("docker")  # a CLI ships as a binary (`cargo install`), not a container
    if not p.dry_run:
        p.root.mkdir(parents=True, exist_ok=True)
    p.run("cargo", "init", "--vcs", "none" if p.in_repo else "git", "--name", p.name)
    # Toolchain pin and the 24 h release-age guard go in before the first dependency resolves.
    p.copy("rust/shared")
    for crate in RUST_DEPS[args.kind]:
        p.run("cargo", "add", *crate)
    p.copy(f"rust/{args.kind}")
    lints = p.render((ASSETS / "rust/cargo-lints.toml").read_text())
    p.edit(
        "Cargo.toml",
        lambda t: re.sub(r"(?m)^(edition = .*)$", r"\1\npublish = false", t, count=1).rstrip("\n") + "\n\n" + lints,
    )
    p.edit(".gitignore", lambda t: ensure_line(ensure_line(t, "/target"), ".env"))
    p.copy_extras("rust")
    if "hooks" in p.extras:
        install_prek(p)
    p.run("cargo", "fmt")
    p.run("cargo", "clippy", "--all-targets", "--", "-D", "warnings")
    p.run("cargo", "test")


# ---------------------------------------------------------------- cli


def parse(argv: list[str]) -> argparse.Namespace:
    root = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    stacks = root.add_subparsers(dest="stack", required=True)

    def stack(name: str, help_: str) -> argparse.ArgumentParser:
        sp = stacks.add_parser(name, help=help_, description=help_)
        sp.add_argument("name", help="project folder name (kebab-case)")
        sp.add_argument("--dir", type=Path, default=Path.cwd(), help="parent directory (default: cwd)")
        for extra in EXTRAS:
            sp.add_argument(f"--no-{extra}", action="store_true", help=f"skip {extra} files")
        sp.add_argument("--dry-run", action="store_true", help="print commands and files without running")
        return sp

    py = stack("python-ai", "Python AI service: uv, FastAPI, LLM adapter class, ruff, pyright, pytest")
    py.add_argument("--llm", choices=sorted(LLM_SDK), required=True, help="LLM provider SDK (ask the user)")
    py.add_argument("--python", default="3.14", help="Python version (default: 3.14)")
    for name, help_ in (
        ("node-api", "TypeScript HTTP API: Node LTS, pnpm, Hono, zod, Biome, Vitest"),
        ("react", "React app: Vite SPA or Next.js, Tailwind, Biome, Vitest"),
        ("dapp", "Foundry contracts + optional React web app with wagmi/viem"),
    ):
        sp = stack(name, help_)
        sp.add_argument("--node", default="26", help="Node.js major for .nvmrc and Docker (default: 26)")
        if name == "react":
            sp.add_argument("--flavor", choices=["vite", "next"], required=True, help="ask the user")
        if name == "dapp":
            sp.add_argument("--web", choices=["vite", "next", "none"], required=True, help="ask the user")
    rs = stack("rust", "Rust crate: api (axum, tokio, tracing) or cli (clap, anyhow); clippy pedantic, cargo-deny")
    rs.add_argument("--kind", choices=["api", "cli"], required=True, help="ask the user")
    rs.add_argument("--rust", help="toolchain major.minor to pin (default: the installed rustc)")
    return root.parse_args(argv)


def main() -> None:
    args = parse(sys.argv[1:])
    if not re.fullmatch(r"[a-z][a-z0-9-]*[a-z0-9]", args.name):
        sys.exit("name must be kebab-case: lowercase letters, digits and hyphens")
    root = (args.dir / args.name).resolve()
    if root.exists() and any(root.iterdir()):
        sys.exit(f"{root} already exists and is not empty")
    values = {
        "__NAME__": args.name,
        "__PKG__": args.name.replace("-", "_"),
        "__PYTHON__": getattr(args, "python", "3.14"),
        "__NODE__": getattr(args, "node", "26"),
        "__RUST__": (args.rust or rust_version()) if args.stack == "rust" else RUST_DEFAULT,
    }
    extras = {e for e in EXTRAS if not getattr(args, f"no_{e}")}
    in_repo = inside_git_repo(root)
    if in_repo and extras & {"ci", "hooks"}:
        extras -= {"ci", "hooks"}
        print(
            f"! {root.parent} is inside a git repository, so {args.name}/ becomes a folder of it: no nested\n"
            "  git init, and no CI or hook files (GitHub and prek read them only at the repository root).\n"
            "  Add them at the root: a CI job with `defaults.run.working-directory` set to this folder,\n"
            "  and a root .pre-commit-config.yaml (assets/dapp/ci/web and assets/dapp/hooks/web show both).\n",
            flush=True,
        )
    stacks = {"python-ai": python_ai, "node-api": node_api, "react": react, "dapp": dapp, "rust": rust}
    try:
        stacks[args.stack](Project(root, values, extras, args.dry_run, in_repo), args)
    except (subprocess.CalledProcessError, OSError) as err:
        failed = " ".join(err.cmd) if isinstance(err, subprocess.CalledProcessError) else str(err)
        partial = f"Partial project left at {root}; delete it before rerunning." if root.exists() else ""
        sys.exit(f"\nScaffold failed at: {failed}\n{partial}\nFix the cause (see the output above), then rerun.")
    print(f"\nDone: {root}\nNext steps: see {root / 'README.md'}")


if __name__ == "__main__":
    main()
