# Writing the technical SPEC

The SPEC says **how** the PRD will be built. Every design choice traces back to a requirement or, for the frontend, to a screen in `uiux.md`; no new requirements appear here (add them to the PRD first). Template: `assets/SPEC.md`. Structure follows the Google design-doc pattern (context, goals/non-goals, design, alternatives, cross-cutting concerns) plus what Spec Kit's plan adds for agents (data model, contracts, project structure, quickstart) and an explicit rules section for coding agents.

Contents: 1 Section guide · 2 Choosing the stack · 3 Diagrams · 4 Decisions · 5 Engineering rules for agents · 6 Quality bar · 7 Size scaling

## 1. Section guide

| § | Section | Write |
|---|---|---|
| 1 | Context and scope | One paragraph linking to the PRD version; for existing repos, the current system summary (from `existing-code.md`) |
| 2 | Technical goals and non-goals | Engineering goals (e.g. "deployable by one person", "no vendor lock-in for LLM") and what you won't build |
| 3 | Architecture | Components and responsibilities; a mermaid diagram; where each FR lives |
| 4 | Tech stack | Table: layer, choice, version policy, reason. Mark user-mandated vs agent-chosen |
| 5 | Project structure | Repo tree: `docs/` for planning, `development/<app>/` for code (feature-first inside each app); one line per folder that matters. An existing repo that kept its own layout shows its real tree |
| 6 | Data model | Entities, key fields, relationships, ownership, indexes for every query filter, migration approach |
| 7 | Interfaces | API endpoints (method, path, request, response, errors, auth), events, contract functions; external integrations with timeout/retry/failure behaviour. Under UI-first, also the **client data interface**: the service functions, types and errors the screens call, which the mock adapter implements first and the API later (`plan.md` §2.1) |
| 8 | Key flows | Sequence diagram or numbered steps for each Must flow, naming the FRs it satisfies |
| 9 | Cross-cutting | Auth and permissions, input validation, error handling, logging and metrics, config and secrets, performance approach for each NFR |
| 10 | AI components | Only if the product uses LLMs: tasks, provider and model setting, prompt location, structured output, guardrails, evals, cost and latency limits, fallback |
| 11 | Testing strategy | Test levels and tools, what runs in CI, test data, what is faked, how ACs map to tests; under UI-first, the service tests that run against both the mock and the HTTP adapter |
| 12 | Environments and deployment | Local setup command, environments (including a preview of the web app in mock mode from phase 1, for client demos), hosting, CI/CD (one root workflow, a job per app folder), migrations, rollback |
| 13 | Engineering rules for agents | §5 below |
| 14 | Alternatives considered | 1-3 real alternatives for the biggest decisions, with why not |
| 15 | Decisions | `D-###` table (§4) |
| 16 | Risks and open technical questions | Technical risks, spikes needed, `Q-###` items that belong to engineering |

## 2. Choosing the stack

- If the user mandated a stack, record it and move on.
- Check whether an available skill writes and scaffolds code for this stack. If so, use its defaults and its scaffold commands for Phase 1 (target folder `development/`), and refer to its coding rules instead of restating them. If not, take these defaults unless the user has a preference: Python: uv/FastAPI; TypeScript: Node LTS, pnpm, Hono; React: Vite or Next.js; Solidity: Foundry; Rust: Cargo with axum or clap.
- Pick a styling approach that expresses the `uiux.md` §7 tokens directly (CSS variables, or a Tailwind theme built from them), so the built UI matches the approved mockups instead of drifting toward a library's default look.
- Otherwise choose mainstream, well-maintained options and ask the user about any choice that is costly to reverse: database, auth provider, hosting, LLM provider, chain, monorepo vs separate repos.
- Prefer fewer moving parts: one deployable, one database, managed services over self-hosted until NFRs demand otherwise.

## 3. Diagrams

Use mermaid (renders on GitHub and in most editors): `flowchart` for architecture, `sequenceDiagram` for flows, `erDiagram` for data. One diagram per concept; at most ~12 nodes each.

## 4. Decisions (lightweight ADRs)

```markdown
| ID | Decision | Why | Alternatives rejected | Status | Date |
|---|---|---|---|---|---|
| D-001 | PostgreSQL via managed Neon | Relational data, free tier, branching for previews | SQLite (no concurrent writes in prod), MongoDB (relational queries) | Accepted | 2026-11-02 |
```

Record every decision made during clarification or design, including agent-chosen ones ("Accepted (agent default)"). Superseded decisions stay with status `Superseded by D-007`. Agents read this table instead of re-asking.

## 5. Engineering rules for agents (§13)

This section is the project's standing instructions for coding agents. Keep it short and concrete:

- Coding rules: 5-10 project-specific rules. If an available coding skill covers the general ones, write "General rules: follow the installed coding skill" and list only what is special here.
- Commands: setup, run, test, lint, type-check, full verify (one line each, copy-pasteable).
- Definition of done for any unit: tests for its ACs pass, verify green, unit status and docs updated, one commit per unit that names its ID (`U07: ...`).
- Boundaries: code goes under `development/<app>/` and planning under `docs/` (when the repo uses that layout); files or areas agents must not modify, secrets handling, when to stop and ask (new dependency with cost, schema change outside the unit, failing test they didn't cause).
- Docs protocol: requirement changes go PRD → UI/UX → SPEC → plan before code (`execute-and-change.md`).

## 6. Quality bar (check before asking for approval)

- [ ] Every Must FR and every NFR appears in §3, §8 or §9 (where it is handled).
- [ ] Every entity in §6 is used by some FR; every endpoint in §7 serves some FR.
- [ ] Every external call has timeout and failure behaviour.
- [ ] Under UI-first, every screen's data needs (uiux.md §6) are met by a function in the client data interface (§7).
- [ ] Every costly or irreversible choice is in Decisions with alternatives.
- [ ] Commands in §13 actually run (or will after Phase 1's scaffold unit).

## 7. Size scaling

| Tier | SPEC shape |
|---|---|
| Small | §3 (a few lines), §6-§7 only for what changes, §11, §13, §15 |
| Medium | All sections, brief; 4-8 pages |
| Large | All sections; split §7 into `docs/spec/<area>.md` files if one file passes ~15 pages |
