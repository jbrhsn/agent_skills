# Clarifying the idea

Contents: 1 Rules · 2 Round procedure · 3 Question bank · 4 Recording answers · 5 Stop condition

## 1. Rules

- Ask only what you can't infer from the user's words or the codebase, and only what changes the output.
- **Blocking** = the answer changes scope, architecture, data model, cost, security posture or timeline. Ask blocking questions first; everything else can be a recorded assumption the user can correct later.
- Up to **5 questions per round**. Use the agent's multiple-choice question tool when one exists; otherwise a numbered list.
- Every question offers concrete options with a recommended default and a one-line trade-off, so "go with your recommendation" is a valid answer.
- Never ask about things the user already decided, or that an available skill for writing code already decides (lint tools, package managers, folder layout).
- One topic per question. No compound "and/or" questions.
- If the user says "you decide": decide, state the decision and why in one line, and record it as a decision (`D-###` in SPEC) or assumption (PRD §11).

## 2. Round procedure

1. Before round 1, restate the idea in 3-5 lines (who, problem, core capability, rough size) and ask the user to confirm or correct it. This catches big misunderstandings cheaply.
2. Build the candidate list from the question bank below; drop anything already known.
3. Rank by impact (blocking first), ask the top 5.
4. Write the answers into the docs immediately (§4), then re-rank. New answers often create new questions.
5. Repeat until the stop condition holds. Typical: 2-3 rounds for small projects, 3-5 for large ones.

## 3. Question bank (pick, don't recite)

**Problem and users**
- Who is the primary user? Are there distinct roles (admin, customer, operator)?
- What do they do today instead, and what does that cost them?
- Why now: deadline, event, customer commitment?

**Outcome and scope**
- What does success look like in numbers (users, conversion, time saved, revenue)?
- What is the smallest release that proves value (the MVP)?
- What is explicitly out of scope for v1?
- Must-have vs nice-to-have for the top 5 capabilities.

**Core flows**
- Walk through the main flow from the user's first touch to the outcome. Where can it fail?
- Which flows need authentication? Which roles can do what?

**Data**
- What data is created, stored, shown? Who owns it? Retention and deletion needs?
- Any personal, payment, health or regulated data (GDPR, HIPAA, PCI, DPDP)?
- Existing data to import or migrate?

**Integrations**
- External systems (payments, email, identity, LLM providers, chains, internal APIs)? Who holds the accounts and keys?

**Quality attributes (NFRs)**
- Expected load: users, requests or transactions per day; peak.
- Latency and availability expectations; acceptable downtime.
- Security and compliance requirements; audit needs.
- Budget limits for hosting, APIs, LLM tokens, gas.
- Platforms: web, mobile, desktop, CLI? Browsers/devices? Accessibility level? Languages?

**Look and feel (only if the product has a UI)**
- Brand assets: logo, colours, fonts? A brand guide?
- Two or three apps or sites whose feel they like, and what they like about them.
- Mood in a few words (calm, playful, premium, no-nonsense); light, dark or both; compact or spacious?
- Who will see the demo first (a client, investors, a portfolio), and on what device?
- With no preference, offer two or three short style directions with a recommendation (`uiux-guide.md` §3) instead of an open question.

**Delivery**
- Deadline or milestones? Who builds it (solo, team, agents only)? Who reviews?
- Hosting/deploy target and environments (staging, production)? Where should the mock-data preview live?
- Must it fit an existing stack, repo or cloud account?
- Do they want a learning plan (what to learn for each phase) or a content plan (what to publish about the build)? Ask only yes or no here; platforms, numbers and current skills are asked once the plan exists (`tracks.md`).

**AI features (only if the product uses LLMs)**
- Which tasks does the model perform? What happens when it is wrong?
- Provider constraints, data residency, cost per request, latency budget?
- How will quality be evaluated (eval set, human review)?

**Smart contracts (only for dApps)**
- Which chains? Upgradeable or immutable? Who holds admin keys (multisig)? Value at risk and audit plan?

## 4. Recording answers

| Answer type | Where it goes |
|---|---|
| A requirement or scope decision | PRD: goals, scope, `FR-###`, `NFR-###` |
| A screen, flow or visual-style answer | `uiux.md`: screens §4-§6, style §7 (the user's own words under Direction) |
| A technical choice | SPEC: Decisions table `D-###` |
| A "you decide" | Decision or assumption, marked as agent-chosen |
| Wants a learning or content plan | Nowhere in the committed docs; remember it for step 8 |
| Still unknown, not blocking | PRD Open questions `Q-###` with the default being assumed |
| Still unknown and blocking | Don't move past PRD approval; ask again or narrow the scope |

## 5. Stop condition

Stop asking when all hold:
- No open question is blocking.
- Every Must requirement has at least one Given/When/Then acceptance criterion you could test.
- MVP scope and non-goals are explicit.
- Load, data sensitivity, deploy target and budget are known or explicitly assumed.
- For a product with a UI: the main devices are known, and the visual direction comes from the user or from a proposal they approved.
