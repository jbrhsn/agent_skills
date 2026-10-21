# Plan

## Goal

Build small budgeting spreadsheets whose formulas stay correct when copied or extended.

**Goal check:** Build a monthly budget sheet from scratch whose totals and percentages stay correct after adding a new row and copying formulas across.


- **Profile:** technical
- **Ladder:** Junior

## Roadmap

Read in this order. Completion checks describe evidence of learning; the files start as briefs, not completed lessons. Effort estimates, when supplied, include study and practice and depend on starting knowledge.

| Chapter | Purpose | Coverage and depth | Prerequisites | Completion check | Effort |
|---|---|---|---|---|---|
| [Cell References](01-formulas/01-references/cell-references/learning.md) | Formulas are only useful once you know how they point at other cells and what happens when they are copied. | Relative references: A1 notation, ranges such as B2:B6; Copying formulas: fill down, how references shift. Chapter depth: Relative references and fill-down behaviour; enough to predict a copied formula before pasting it. | None specified | Given a copied formula, predict the references it will contain in a new cell and check the prediction in a spreadsheet. | Not estimated |
| [Absolute References](01-formulas/01-references/absolute-references/learning.md) | Some formulas must keep pointing at one fixed cell when copied. | Anchoring with $; Mixed references. Chapter depth: Dollar-sign anchoring for rows, columns, or both. | Cell References | Write a percent-of-total column that stays correct when copied down. | Not estimated |

## Structure

```
repo/
├── 01-formulas/
│   ├── 01-references/
│   │   ├── cell-references/
│   │   │   ├── learning.md
│   │   │   ├── examples.md
│   │   │   ├── practice.md
│   │   ├── absolute-references/
│   │   │   ├── learning.md
│   │   │   ├── examples.md
│   │   │   ├── practice.md
```

<!-- Keep this summary and the input plan.yaml or plan.json consistent when scope changes. The scaffolder reads that input, not PLAN.md. Preserve existing learner work when updating files. -->
