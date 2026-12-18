# Review, simplify and refactor

Contents: 1 Pick the mode · 2 Review process · 3 Checklist · 4 Simplify mode · 5 Refactoring moves · 6 Report format

## 1. Pick the mode

| The user asks | Mode | Bloat is |
|---|---|---|
| "Review this", "is this production ready?" | Review (§2-3): find and rank problems, fix only with agreement | Minor, unless it hides a bug |
| "Clean this up", "simplify", "too complex", "reduce the code", "remove dead code" | Simplify (§4): make the code smaller with identical behaviour | The main target |
| A refactor as part of a feature | Neither: finish the feature first, then propose the refactor separately | Out of scope |

## 2. Review process

1. Read the code and its tests before judging. Find the entry points and the data flow.
2. Run `scripts/verify.py` to get the baseline (lint, types, tests). Note what already fails or is skipped (exit `2`).
3. List issues by severity (§3). Fix in that order, one concern per commit/diff.
4. Keep behaviour identical during refactors; tests must pass before and after each step. If there are no tests around the code you change, add characterization tests first.
5. Re-run verification. Report what changed and what you deliberately left alone.

Do not mix refactoring with feature work in one change. Do not rewrite working code for style alone; follow the repo's conventions.

## 3. Checklist

**Blockers (fix now)**
- Bugs, wrong results, unhandled error paths, race conditions.
- Security: unvalidated input, injection, secrets in code/logs, missing auth checks, reentrancy/access control in contracts.
- Data loss risks: destructive operations without guards, missing transactions.

**Major**
- Missing tests for public behaviour or for a bug being fixed.
- Business logic in edges (routes, components, scripts) instead of services/functions.
- Hidden globals, import-time side effects, clients created per request.
- `Any`/`any`, unchecked casts, swallowed exceptions, silent fallbacks that hide missing data.
- Missing timeouts on network calls; N+1 queries; unbounded loops/fan-out.
- Rust: `unwrap()` outside tests, `unsafe` without a `// SAFETY:` note, blocking calls or a `std::sync` guard held across `.await`, `Rc<RefCell>` or clones used to dodge a design problem, `anyhow` in a library API, `#[allow]` without a reason.

**Minor (in review mode, only if touching the code anyway)**
- Dead code, unused deps, duplicated blocks, the bloat catalog (`principles.md` §14).
- Unclear names, oversized functions/files, comments that restate code.

## 4. Simplify mode

Goal: the same behaviour in less, plainer code. Success is measured, not felt: the net line count goes down, verify is no worse than at the start, and no public behaviour changes.

1. **Baseline.** Run `scripts/verify.py` and record the result. If the code you'll touch has no tests, add characterization tests for its public behaviour first: without them you can't show that nothing changed.
2. **Find dead code with tools, not by eye.** Run what fits the stack and treat the output as candidates to check, not as truth (dynamic imports, reflection, framework entry points and public library APIs show up as false positives):

   | Stack | Tool | Finds |
   |---|---|---|
   | TypeScript / React | `pnpm dlx knip` | Unused files, exports, dependencies |
   | Python | `uvx vulture src`; `uvx ruff check --select F401,F841,ERA001` | Unused functions, imports, variables, commented-out code |
   | Rust | `cargo clippy` dead-code warnings; `cargo machete` or `cargo shear` | Unused items and dependencies |
   | Solidity | `forge build` warnings; `slither . --detect dead-code` | Unused functions and variables |
   | Any | `git grep -n <name>` | Callers of a symbol before you remove or inline it |

3. **Apply moves in this order**, smallest and safest first, running the tests after each one:
   1. Delete dead code, unused dependencies, commented-out code and leftover debug output.
   2. Remove options, parameters and branches that every caller sets the same way.
   3. Inline single-use wrappers, pass-through functions and one-implementation interfaces.
   4. Turn stateless classes into functions.
   5. Replace hand-written code with the standard library or an existing dependency.
   6. Merge duplicated blocks (three or more copies, or two that must change together).
   7. Flatten control flow: guard clauses, early returns, no nesting deeper than 2-3.
   8. Collapse layers that only pass data through.

   Stop a move as soon as the code gets harder to read: clarity beats line count.
4. **Leave alone:** public APIs that other code or users depend on (propose the change instead), behaviour you can't test, and code outside the area the user pointed at.
5. **Report** with the format in §6, including the net line change from `git diff --stat`.

## 5. Refactoring moves (smallest first)

| Smell | Move |
|---|---|
| Long function | extract pure helper functions; keep the original as the orchestrator |
| Same block 3+ times | extract one function with parameters |
| Stateless class | convert to module functions |
| Function passing the same 3+ deps around | group into a class holding them |
| Deep nesting | guard clauses, early returns |
| Flag parameter switching behaviour | split into two functions |
| God module | split by responsibility into a feature folder |
| Re-validation in inner layers | validate at the edge, pass typed data |
| Hand-rolled retry/HTTP/date/crypto | replace with SDK/standard library |

## 6. Report format

```
Summary: <one line on overall state>

Blockers
- path:line — problem — fix

Major
- ...

Minor
- ...

Simplified (simplify mode): <files> — <net lines, e.g. -184 / +31> — behaviour unchanged, tests: <result>
Left alone: <what you deliberately didn't touch, and why>
Verified: <commands run and results, including failures that predate the change>
```

Lead with what matters; skip praise and style nits the formatter would fix.
