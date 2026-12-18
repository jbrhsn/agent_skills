# PRD: {{PROJECT}}

- **Status:** Draft
- **Version:** 0.1
- **Updated:** {{DATE}}
- **Owner:** {{owner}}

## 1. Summary

{{3-5 sentences: what it is, for whom, why now.}}

## 2. Problem

{{Who has the problem, how often, what it costs them today, evidence.}}

## 3. Users

| Role | Goal | Main pain | Frequency |
|---|---|---|---|
| {{role}} | {{goal}} | {{pain}} | {{daily/weekly}} |

## 4. Goals and non-goals

**Goals**
- {{measurable goal, linked to SC-###}}

**Non-goals**
- {{plausible thing we deliberately won't do}}

## 5. Success metrics

| ID | Metric | Target | Measured by | By when |
|---|---|---|---|---|
| SC-001 | {{metric}} | {{target}} | {{method}} | {{date}} |

## 6. Scope

- **MVP:** {{smallest release that proves value; list FR IDs}}
- **Later:** {{next releases}}
- **Out:** {{explicitly excluded}}

## 7. Functional requirements

### FR-001 · {{Title}}

- **Priority:** Must
- **Story:** As a {{role}}, I want {{capability}}, so that {{benefit}}.
- **Acceptance criteria:**
  - AC1: Given {{context}}, when {{action}}, then {{observable outcome}}.
  - AC2: Given {{failure context}}, when {{action}}, then {{observable outcome}}.
- **Notes:** {{edge cases, related NFRs}}

## 8. Non-functional requirements

### NFR-001 · {{Title}}

- **Category:** {{performance / security / privacy / availability / accessibility / cost / ...}}
- **Requirement:** {{measurable statement}}
- **Verification:** {{how and when it is checked}}

## 9. User flows

1. {{Key flow: numbered task steps, including failure branches. Screens and interactions belong in uiux.md.}}

## 10. Data and integrations

- **Data:** {{what is stored, sensitivity, retention, deletion}}
- **Integrations:** {{external systems and what they are used for}}

## 11. Constraints and assumptions

- **Constraint:** {{deadline, budget, platform, regulation, mandated technology}}
- **Assumption:** {{believed true, not confirmed; who can confirm}}

## 12. Risks

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| {{risk}} | {{L/M/H}} | {{L/M/H}} | {{mitigation}} |

## 13. Release plan

| Milestone | Contents (FR IDs) | Plan phases | Target date |
|---|---|---|---|
| MVP | {{FR-001, ...}} | {{1-2}} | {{date}} |

## 14. Open questions

| ID | Question | Blocking? | Default assumed | Owner | Status |
|---|---|---|---|---|---|
| Q-001 | {{question}} | {{yes/no}} | {{default}} | {{who}} | Open |

## 15. Changelog

| Date | Version | Change | Why |
|---|---|---|---|
| {{DATE}} | 0.1 | Initial draft | — |
