# Node.js, npm, and TypeScript

Use the target project's declared Node version, package manager, manifest, lockfile, and workspace configuration. Node has no `.venv` equivalent: project-local dependencies and package-manager scripts provide the execution boundary. Prefer an existing `npm run <script>` command because npm runs it from the package root with local `node_modules/.bin` available. Preserve pnpm, Yarn, Bun, or another established package manager instead of switching it to npm.

Before executing newly authored Node or TypeScript automation, save it under the target project's `.temp/` with an explicit `.mjs`, `.cjs`, `.js`, or supported TypeScript extension, then run that file through the project's established toolchain. Do not use `node -e`, `node --eval`, stdin, or a shell command string for generated program source. Use `.mjs` or `.cjs` where the package module type would otherwise be ambiguous.

Use project-local tools and pinned dependencies. Do not rely on a globally installed binary or let `npx`/`npm exec` fetch an undeclared package for routine work. `npm exec --no -- <tool>` is suitable when the tool is already installed locally. Use `npm ci` only for a deliberate clean install with a compatible lockfile; it removes `node_modules` and fails when the manifest and lockfile disagree. Use the existing install command for intentional dependency changes or first-time setup.

In a monorepo, identify the owning package and run its scripts with the declared workspace mechanism; success in a neighboring package does not verify the changed one. Check ESM/CommonJS mode, package exports, and runtime support before changing imports. Type checking alone does not prove that the emitted package can load in its target runtime.

For scripts that call Python, launch Python with `uv run --python PROJECT/.venv/bin/python python SCRIPT.py`; do not call a configured interpreter directly as a fallback. Pass process arguments as arrays rather than composing shell strings, keep the target working directory explicit, and propagate nonzero exit status.

## Async work and resources

### Worked corrections

| Trigger | Incorrect approach | Correction criteria | Discriminating check |
|---|---|---|---|
| Caller needs all async results | `items.forEach(async ...)` followed by success | Await every operation, sequentially or with a justified concurrency bound; observe rejection | Hold one promise pending and reject another; assert caller cannot report successful completion early |
| Timeout around a mutation | `Promise.race` followed by a new write identity | Propagate supported abort; a timeout still follows the service's established replay/status contract | Simulate commit before timeout and inspect durable state after recovery |
| Package export/module-mode changes | Type-check source and declare packaging valid | Build and load the emitted entrypoint using the supported runtime and consumer mode | Import/require actual built output in the intended consumer fixture; missing exports fail the check |

Await or deliberately supervise promises so failures have an owner; `forEach(async ...)` does not wait for its callbacks. Bound parallel work rather than launching an unbounded `Promise.all`. A timeout implemented with `Promise.race` does not cancel the losing operation: propagate a supported abort signal and reconcile ambiguous writes. Avoid synchronous CPU or filesystem work on request paths when it blocks the event loop.

For large streams, preserve backpressure and observe completion/errors at every boundary. Prefer the project's supported pipeline API over unmanaged chains of `pipe` calls; close resources on abort and error. Check the installed Node version against [stream documentation](https://nodejs.org/api/stream.html).

## Verification

Use the owning package's configured lint, typing, tests, and build where relevant. For import/export or packaging changes, exercise loading the emitted artifact under supported module modes. For async or streaming changes, include rejection, abort, slow-consumer, and cleanup cases that prove the affected contract.
