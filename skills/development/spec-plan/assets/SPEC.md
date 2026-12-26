# Technical spec: {{PROJECT}}

- **Status:** Draft
- **Version:** 0.1
- **Updated:** {{DATE}}
- **Implements:** [PRD](PRD.md) v0.1 · [UI/UX](uiux.md) v0.1 (when the product has a UI)

## 1. Context and scope

{{One paragraph. For an existing repo, add a "Current system" summary: stack, structure, relevant modules with paths, baseline test status, conventions to follow.}}

## 2. Technical goals and non-goals

**Goals**
- {{engineering goal}}

**Non-goals**
- {{what we won't build or optimize}}

## 3. Architecture

{{Components and their responsibilities; where each FR lives.}}

```mermaid
flowchart LR
  user([User]) --> web[Web app]
  web --> api[API]
  api --> db[(Database)]
```

## 4. Tech stack

| Layer | Choice | Version policy | Reason | Source |
|---|---|---|---|---|
| {{layer}} | {{choice}} | {{e.g. current LTS}} | {{why}} | {{user / agent default}} |

## 5. Project structure

```
docs/            planning: PRD, UI/UX, mockups, SPEC, plan
development/
  {{web/}}         {{frontend, feature-first; src/mocks/ holds the UI-first mock adapters and data}}
  {{api/}}         {{backend, feature-first}}
.github/         CI for every app (one job per folder)
```

{{One line per folder that matters. For an existing repo that keeps its own layout, show the real tree.}}

## 6. Data model

```mermaid
erDiagram
  USER ||--o{ ITEM : owns
```

| Entity | Key fields | Notes (ownership, indexes, retention) |
|---|---|---|
| {{entity}} | {{fields}} | {{notes}} |

**Migrations:** {{tool and approach}}

## 7. Interfaces

| Method | Path / function | Purpose (FR) | Auth | Request → Response | Errors |
|---|---|---|---|---|---|
| {{POST}} | {{/items}} | {{FR-001}} | {{role}} | {{shape}} | {{4xx cases}} |

**Client data interface:** {{UI-first: one service module per feature (functions, types, errors) that screens call. A mock adapter implements it in the UI phases and the HTTP adapter later; `{{VITE_DATA_SOURCE=mock|api}}` picks one, per feature if needed.}}

**External integrations:** {{system, purpose, timeout, retry, failure behaviour}}

## 8. Key flows

```mermaid
sequenceDiagram
  actor U as User
  U->>API: {{request}}
  API-->>U: {{response}}
```

{{One diagram or numbered list per Must flow, naming the FRs it satisfies.}}

## 9. Cross-cutting concerns

- **Auth and permissions:** {{model}}
- **Validation and errors:** {{where input is validated; error format}}
- **Observability:** {{logs, metrics, alerts}}
- **Config and secrets:** {{env vars, secret store}}
- **Performance:** {{approach per performance NFR}}
- **Security and privacy:** {{threats considered, data protection}}

## 10. AI components

{{N/A if the product has no LLM features. Otherwise: tasks, provider/model setting, prompt location, structured output, guardrails, evals, cost and latency limits, fallback.}}

## 11. Testing strategy

| Level | Tool | Scope | Runs in |
|---|---|---|---|
| Unit | {{tool}} | {{scope}} | {{CI}} |

{{Test data, what is faked, how ACs map to tests (`FR-###/AC#` in test names). With UI-first, the same service tests run against the mock and the HTTP adapter, so the mocks can't drift from the real API.}}

## 12. Environments and deployment

- **Local setup:** `{{command}}`
- **Environments:** {{local, preview (web app in mock mode, from phase 1, for client demos), staging, production}}
- **Hosting:** {{where}}
- **CI/CD:** {{pipeline}}
- **Rollback:** {{how}}

## 13. Engineering rules for agents

- **Coding rules:** {{5-10 project rules; if a coding skill is installed, "General rules: follow the installed coding skill" plus what is special here}}
- **Commands:** setup `{{cmd}}` · run `{{cmd}}` · test `{{cmd}}` · verify `{{cmd}}`
- **Definition of done:** the unit's tests pass, verify is green, the unit's status and docs are updated, one commit per unit starting with its ID.
- **Boundaries:** {{do-not-touch areas, when to stop and ask}}
- **Docs protocol:** requirement changes go PRD → UI/UX → SPEC → plan before code.

## 14. Alternatives considered

| Option | Why not |
|---|---|
| {{alternative}} | {{reason}} |

## 15. Decisions

| ID | Decision | Why | Alternatives rejected | Status | Date |
|---|---|---|---|---|---|
| D-001 | {{decision}} | {{why}} | {{alternatives}} | Accepted | {{DATE}} |

## 16. Risks and open technical questions

- {{risk or spike needed}}
