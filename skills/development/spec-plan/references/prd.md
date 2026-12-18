# Writing the PRD

The PRD says **what** to build and **why**, for whom, and how success is measured. No technology choices. Template: `assets/PRD.md`. Its structure merges the lean product one-pager (problem first, goals and non-goals), Spec Kit's specification (prioritized stories, Given/When/Then, numbered requirements, measurable success criteria) and the requirement/NFR split common to large-company PRDs.

Contents: 1 Section guide · 2 Requirement format · 3 Acceptance criteria · 4 NFR format · 5 Quality bar · 6 Size scaling

## 1. Section guide

| § | Section | Write |
|---|---|---|
| 1 | Summary | 3-5 sentences: what, for whom, why now. Readable by a stakeholder in 30 seconds |
| 2 | Problem | Who hurts, how much, evidence (data, quotes, incidents), cost of doing nothing |
| 3 | Users | Table of roles: goal, main pain, how often they use it |
| 4 | Goals and non-goals | 3-5 goals tied to success metrics; non-goals are plausible things you deliberately won't do |
| 5 | Success metrics | `SC-###`: metric, target, how measured, by when |
| 6 | Scope | MVP / Later / Out. MVP = the smallest release that proves value |
| 7 | Functional requirements | `FR-###` (§2), grouped by capability, Must first |
| 8 | Non-functional requirements | `NFR-###` (§4) |
| 9 | User flows | The 2-5 key flows as task steps (or a mermaid flowchart) with failure branches. Screens, layout and interactions belong in `uiux.md`, which walks these flows screen by screen |
| 10 | Data and integrations | What data exists, sensitivity, retention; which external systems, at product level |
| 11 | Constraints and assumptions | Deadline, budget, platform, regulation; each assumption marked so it can be challenged |
| 12 | Risks | Risk, likelihood, impact, mitigation |
| 13 | Release plan | Milestones (MVP → v1 → later), each mapped to phases in the plan |
| 14 | Open questions | `Q-###`: question, blocking?, default assumed, owner, status |
| 15 | Changelog | Date, version, what changed, why |

## 2. Requirement format

```markdown
### FR-003 · Reset password by email

- **Priority:** Must
- **Story:** As a registered user, I want to reset my password by email, so that I can regain access without support.
- **Acceptance criteria:**
  - AC1: Given a registered email, when I request a reset, then I receive a single-use link valid for 30 minutes.
  - AC2: Given an expired or used link, when I open it, then I see an error and can request a new link.
  - AC3: Given an unregistered email, when I request a reset, then I see the same confirmation message (no account enumeration).
- **Notes:** Rate-limit requests per email and per IP (see NFR-004).
```

- Heading `### FR-### · Title` is required; the plan checker parses it.
- Priority (MoSCoW): **Must** (MVP fails without it), **Should** (important, not blocking launch), **Could** (if time allows), **Won't** (explicitly not this release; keep it so nobody re-adds it).
- One capability per requirement. If a requirement needs more than about 5 acceptance criteria, split it.
- Write the behaviour, not the implementation: "user receives a reset link", not "API sends via SendGrid".

## 3. Acceptance criteria (Given/When/Then)

- Format: `ACn: Given <state/context>, when <action/event>, then <observable outcome>.`
- Observable and testable: a test can assert it. Ban vague words: "fast", "user-friendly", "properly", "etc.". Use numbers.
- Cover the happy path, at least one failure path, and the edge cases that matter (empty, duplicate, unauthorized, limits).
- Each AC becomes at least one test in the plan, cited as `FR-003/AC2`.

## 4. NFR format

```markdown
### NFR-002 · API latency

- **Category:** Performance
- **Requirement:** p95 latency of read endpoints ≤ 300 ms at 50 requests/second.
- **Verification:** Load test in CI on staging (k6), run before each release.
```

Categories to consider: performance, scalability, availability, security, privacy, compliance, accessibility, observability, cost, maintainability, portability. Only write the ones that constrain this product; each needs a number and a verification method.

## 5. Quality bar (check before asking for approval)

- [ ] A newcomer understands the problem and MVP from §1-§6 alone.
- [ ] Every Must/Should FR has a story and ≥1 testable AC with a failure path.
- [ ] Non-goals exist and are specific.
- [ ] Every success metric has a target and a measurement method.
- [ ] No tech choices (frameworks, databases, vendors) unless the user mandated them; mandated ones go to §11 Constraints.
- [ ] Open questions list the default being assumed.

## 6. Size scaling

| Tier | PRD shape |
|---|---|
| Small (one feature or change) | §1, §4, §6, §7, §14 only; 1-2 pages |
| Medium (new product MVP) | All sections, short; 3-6 pages |
| Large (multi-team, multi-release) | All sections; split §7 by capability area; consider one PRD per release |
