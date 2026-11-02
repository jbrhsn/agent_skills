# Executing units and changing the plan

Contents: 1 Executing a unit · 2 When reality disagrees with the plan · 3 Changing requirements · 4 Keeping docs honest

## 1. Executing a unit

1. `check_plan.py --next` lists units whose dependencies are all `done`. Take the lowest ID unless the user picks another. Parallel agents each take a different ready unit.
2. Read the unit, the FRs/NFRs it covers (PRD), and the SPEC sections it touches. Nothing else is required context.
3. Set its status to `in-progress` (and run `check_plan.py --write` so the index shows it).
4. Implement following the SPEC's engineering rules (§13). Write the unit's tests first when practical.
5. Run the unit's **Verify** commands. All tests listed in the unit must pass; tick them (`- [x]`).
6. Set status `done`, run `check_plan.py --write`, commit with the unit ID first: `U07: reset password by email`.
7. Report: what changed, tests added, anything deferred (as a new unit or `Q-###`, never silently).

Never start a unit whose dependencies aren't `done`. Never mark a unit `done` with failing or unticked tests.

## 2. When reality disagrees with the plan

| Situation | Do |
|---|---|
| Unit is bigger than expected | Stop, split it into new units with new IDs (keep the original ID for the first part), update deps, continue |
| Missing prerequisite discovered | Add a new unit, make the current one depend on it, set current to `blocked: needs U12` |
| A step turns out unnecessary | Remove the step; note it in the unit's Done-when line |
| Design doesn't work | Stop coding. Propose the SPEC change to the user, record it as a decision (`D-###`, superseding the old one), then update affected units |
| Test reveals an ambiguous AC | Ask the user; record the answer in the PRD AC, then continue |

## 3. Changing requirements

Change flows top-down. Never edit code first.

1. **PRD:** edit or add `FR`/`NFR`/`AC`; removed requirements get priority `Won't` with a reason, not deletion. Add a Changelog line (date, version bump, what, why).
2. **SPEC:** update affected sections; add a decision if the "how" changed.
3. **Plan:** add new units (new IDs at the end of the numbering), edit `todo` units, mark obsolete ones `dropped`. Done units that need rework get a new follow-up unit; don't reopen history.
4. `check_plan.py --write`, and tell the user what changed in the plan (units added, dropped, re-ordered).

## 4. Keeping docs honest

- The docs live in git next to the code; review them in the same PRs.
- A unit isn't done until its doc updates are done (status, ticked tests, any decisions).
- At each phase end, check the phase's exit criteria with the user, and note anything learned in the next phase's Goal or in Decisions.
- If the docs and the code disagree, the user decides which is right; fix the other one.
