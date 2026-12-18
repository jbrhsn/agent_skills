# UI/UX: {{PROJECT}}

- **Status:** Draft
- **Version:** 0.1
- **Updated:** {{DATE}}
- **Implements:** [PRD](PRD.md) v0.1
- **Mockups:** [wireframes.html](wireframes.html) (open in any browser)

## 1. Experience goals

- {{3-5 principles that settle design arguments, each tied to a user goal in PRD §3, e.g. "booking takes one screen and one tap after login"}}

## 2. Users, devices and context

| Role (PRD §3) | Main device | Where and when they use it | What they need first |
|---|---|---|---|
| {{role}} | {{phone / desktop / tablet}} | {{context}} | {{first need}} |

## 3. Information architecture

```mermaid
flowchart TD
  home["SCR-01 · {{Home}}"] --> detail["SCR-02 · {{Detail}}"]
```

- **Navigation:** {{pattern (top bar, sidebar, bottom tabs) and what is always reachable}}
- **Entry points:** {{where users arrive from: link, notification, search}}

## 4. Screen inventory

| ID | Screen | Purpose | Roles | Serves |
|---|---|---|---|---|
| SCR-01 | {{name}} | {{one line}} | {{role}} | {{FR-001}} |

## 5. Interaction flows

### Flow 1: {{name}} ({{FR-001}})

```mermaid
flowchart LR
  a["SCR-01"] -->|{{action}}| b["SCR-02"]
  b -->|{{failure}}| err["SCR-02 error state"]
```

1. {{step naming the screen and the action, including the failure branch}}

## 6. Screens

### SCR-01 · {{Name}}

- **Layout:** {{regions in reading order, e.g. header, filter bar, card grid, sticky primary action}}
- **Content:** {{real labels, fields and actions; name the one primary action}}
- **States:** empty {{...}} · loading {{...}} · error {{...}} · success {{...}}
- **Interactions:** {{what each action does, validation, where it navigates}}
- **Small screens:** {{what changes below the mobile breakpoint}}

## 7. Visual style

- **Direction:** {{the user's own words: mood, brand, reference apps or sites}}
- **Source:** {{user brief / brand guide / agent proposal the user approved}}
- **Theme:** {{light / dark / both}}
- **Density:** {{compact / comfortable / spacious, and why}}

| Token | Value | Use |
|---|---|---|
| `--color-bg` | {{#ffffff}} | page background |
| `--color-surface` | {{#f6f7f9}} | cards, panels |
| `--color-text` | {{#111827}} | body text |
| `--color-muted` | {{#6b7280}} | secondary text |
| `--color-primary` | {{#4f46e5}} | primary actions, links |
| `--color-on-primary` | {{#ffffff}} | text on primary |
| `--color-danger` | {{#dc2626}} | errors, destructive actions |
| `--font-body` | {{system-ui, sans-serif}} | body |
| `--font-heading` | {{same as body}} | headings |
| `--radius` | {{12px}} | cards, inputs, buttons |
| `--space` | {{4px scale: 4, 8, 12, 16, 24, 32, 48}} | spacing |
| `--shadow` | {{0 1px 3px rgb(0 0 0 / 0.08)}} | raised surfaces |

- **Layout system:** {{max content width, columns, breakpoints (e.g. 640 / 1024 px)}}
- **Imagery and icons:** {{photo style, illustration, icon set}}

## 8. Components

| Component | Variants and states | Used on |
|---|---|---|
| {{Button}} | {{primary, secondary, danger; hover, focus, disabled, loading}} | {{SCR-01}} |

## 9. Accessibility

- **Target:** WCAG 2.2 AA.
- **Contrast:** text 4.5:1, large text and UI parts 3:1, checked against §7 tokens.
- **Keyboard:** every action reachable, visible focus, logical order.
- **Forms:** visible labels, errors tied to their field, nothing conveyed by colour alone.
- **Motion:** honours reduced-motion settings.

## 10. Content and microcopy

- **Voice:** {{e.g. plain, warm, second person}}
- **Errors:** {{say what happened and what to do next; never blame the user}}
- **Empty states:** {{explain what will appear and the action that fills it}}

## 11. Mock data

The sample data the wireframes and the UI-first phases use. Realistic values, never "Lorem" or "Test 1": clients judge a screen by whether it looks like their world.

| Entity | Sample records | Edge cases to show |
|---|---|---|
| {{entity}} | {{3-5 realistic records}} | {{long name, zero items, past date, failed payment}} |

## 12. Changelog

| Date | Version | Change | Why |
|---|---|---|---|
| {{DATE}} | 0.1 | Initial draft | — |
