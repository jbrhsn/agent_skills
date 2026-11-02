# Review and refactor

Contents: 1 Process · 2 Checklist · 3 Refactoring moves · 4 Report format

## 1. Process

1. Read the code and its tests before judging. Find the entry points and the data flow.
2. Run `scripts/verify.py` to get the baseline (lint, types, tests). Note what already fails or is skipped (exit `2`).
3. List issues by severity (below). Fix in that order, one concern per commit/diff.
4. Keep behaviour identical during refactors; tests must pass before and after each step. If there are no tests around the code you change, add characterization tests first.
5. Re-run verification. Report what changed and what you deliberately left alone.

Do not mix refactoring with feature work in one change. Do not rewrite working code for style alone; follow the repo's conventions.

## 2. Checklist

**Blockers (fix now)**
- Bugs, wrong results, unhandled error paths, race conditions.
- Security: unvalidated input, injection, secrets in code/logs, missing auth checks, reentrancy/access control in contracts.
- Data loss risks: destructive operations without guards, missing transactions.

**Major**
- Missing tests for public behaviour or for a bug being fixed.
- Business logic in edges (routes, components, scripts) instead of services/functions.
- Hidden globals, import-time side effects, clients created per request.
- `Any`/`any`, unchecked casts, swallowed exceptions.
- Missing timeouts on network calls; N+1 queries; unbounded loops/fan-out.

**Minor (only if touching the code anyway)**
- Dead code, unused deps, duplicated blocks, bloat patterns (principles.md §14).
- Unclear names, oversized functions/files, comments that restate code.

## 3. Refactoring moves (smallest first)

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

## 4. Report format

```
Summary: <one line on overall state>

Blockers
- path:line — problem — fix

Major
- ...

Minor
- ...

Verified: <commands run and results>
```

Lead with what matters; skip praise and style nits the formatter would fix.
