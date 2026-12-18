<!-- spec-plan:layout -->
## Repository layout

| Folder | Holds |
|---|---|
| `__DOCS__/` | Planning and documentation only: PRD, UI/UX, mockups, SPEC, development plan |
| `development/` | All source code, tests, and app config, one folder per app (`web/`, `api/`, `contracts/`) |
| `learnings/` | Optional: the learning track for this project, made with the `create-learning-repo` skill |
| `content-creation/` | Optional: posts and articles about the project, one folder per post, plus `voice.md` |

- New source files go under `development/<app>/`, never at the root or in `__DOCS__/`. Planning and notes never go in `development/`.
- The root keeps only repo-wide files: `README.md`, `AGENTS.md`, `.github/` workflows, git hook config, `.gitignore`, licence.
- Run app commands from the root with a folder flag (`pnpm --dir development/web test`, `uv run --directory development/api pytest`), or as `__DOCS__/SPEC.md` §13 lists them.
