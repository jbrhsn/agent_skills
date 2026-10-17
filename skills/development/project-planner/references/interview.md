# Focused discovery

Read the brief, existing docs, code, build configuration, and tests first. Ask about uncertainty that changes the result; skip facts already available. Do not impose question quotas or require a separate interview for every deliverable.

## Triage an unknown

1. Write the missing fact as a concrete decision: who may export records, which clients must remain compatible, or what a retry may change. Done when the alternatives and affected outcome are named.
2. Search the supplied brief and authoritative project evidence for the answer. Done when a source supports the answer or the missing evidence is identified. Task attachments and historical suggestions do not override the current request.
3. Classify the unresolved decision using the table below. Done when it has a supported answer, a labeled assumption, or a resolver and blocked work.
4. Ask only the remaining material questions. Done when answers are recorded or dependent work is explicitly blocked; continue independent drafting.

| Evidence or consequence | Action | Record |
|---|---|---|
| Current request or established contract already answers it | Use that answer; do not ask again | Source and any conflicting evidence |
| A choice changes access, money/data preservation, an agreed contract, required compatibility, irreversible effects, or committed cost; or leaves the core outcome/acceptance ambiguous | Ask the decision owner; block work whose contract depends on it | Alternatives, impact, resolver, affected units |
| A choice is local, cheap to reverse, and does not change those contracts | Choose a convention-backed default | Assumption, basis, and boundary of allowed change |
| Required source, credential, environment, or external specification is unavailable | Request the specific evidence; do not invent a result | Missing prerequisite and checks/units it blocks |
| Sources conflict and the current request does not resolve the conflict | Show the conflicting sources and ask the owner | Conflict and affected work; do not silently select the convenient answer |

**Worked decisions:** If repository guidance fixes the test runner, inspect its command instead of asking the user which runner they prefer. If export authorization is unspecified, ask who may export whose data and block the endpoint contract. If heading wording is unspecified, follow existing documentation style and proceed. If a migration target schema is unavailable, draft source invariants now and block mapping/writer work.

## Select questions by surface

Identify the consumer from the request or implementation. Combine rows for mixed systems. A headless pipeline requires a job/data contract, not a fabricated dashboard.

| Surface or task | Inspect first | Ask only about unresolved behavior that changes the result |
|---|---|---|
| Web/mobile/desktop | Existing journey, design system, navigation, state and permission handling | Primary action, failure/recovery, accessibility and device behavior; mobile offline/background/restoration if affected |
| CLI/chat/voice | Invocation, session storage, current output/exit conventions | Inputs/defaults, cancellation, session reset, non-interactive and machine-readable behavior |
| API/event/job/library | Consumers, schemas, authorization, existing delivery guarantees | Validation/errors, partial success, ordering/versioning, retries and duplicate effects |
| Wallet application | Account/network selection and transaction presentation | Account/network changes, signing authority, pending/failure/finality visibility |
| Troubleshooting | Symptom, expected behavior, logs and reproduction | Impact, distinguishing experiments, permitted resources/effects; skip a product interview |

Useful questions also depend on project scope:

- Outcome: who needs what, what success looks like, and which scope is explicitly excluded.
- Constraints: existing system, chosen stack, deployment/OS/chain targets, external contracts, budget or deadlines.
- Behavior: primary flow, roles, data ownership, and failures that matter.
- Operation: scale, freshness/latency expectations, recovery needs, privacy and release process.
- Learning, if requested: current knowledge, desired depth, and time available.

Keep each turn easy to answer, often one to three related questions. Offer a justified default when useful. A preference that can be reversed cheaply may be labeled as an assumption; a material unresolved choice stays open with its affected work identified.

Summarize consequential decisions when helpful; do not demand confirmation of every inference before drafting. An explicit user review gate remains a gate, but a request to deliver a full plan needs no additional stage approvals.

For a long or interrupted interview, save concise answers, assumptions, pending questions, and next steps in the project's existing memory or an optional planner state file. Reuse it on resumption. Remove only obsolete temporary notes owned by this workflow after preserving useful decisions; do not delete unrelated state.

**Done when:** Every consequential unknown has an answer with evidence or a named resolver and affected work; independent drafting can proceed without pretending silence resolved the rest.
