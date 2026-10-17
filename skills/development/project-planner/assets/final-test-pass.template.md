# <Project> — Release Verification

**Requirements / contracts / plan:** <links>

**Candidate revision or artifact:** <identifier>

**Environment and dataset/device/chain:** <reproducible conditions>

**Status:** Planned | In progress | Complete with evidence

Select checks relevant to release risk. Reference existing tests rather than copying the whole suite; add release-specific cases when needed. Planned tests are not passed tests.

## Coverage and evidence

| Outcome / requirement | Check or test reference | Expected versus observed | Result | Evidence / limitation and owner |
|---|---|---|---|---|
| <ID / named behavior> | <authoritative case and real/proposed command> | <expected output/effects; actual observation or not run> | Not run / Pass / Fail | <revision/environment and evidence link; missing access or next owner> |

For example, an authorization check expects no foreign-account data and no stored changes; a replay check expects the declared durable invariant. Record actual observations against those expectations, not only an exit code. These are check-selection examples, not prefilled pass results; remove this instruction from the finished document.

## Integrated journeys and recovery

| Check ID | Setup / action | Observable expected result | Result / evidence |
|---|---|---|---|
| <ID> | <primary flow> | <…> | Not run |
| <ID> | <interruption, retry, recovery> | <…> | Not run |

## Performance and operational checks

| Property | Workload / measurement method | Target and basis | Measured result |
|---|---|---|---|
| <relevant NFR> | <…> | <confirmed / proposed> | Not run |

<Relevant authorization/isolation, upgrade/migration, restore, release-build/device, freshness/finality, compatibility, observability, and rollout/recovery checks. Omit irrelevant categories.>

## Defects and release decision

| Finding | Impact | Owner / next action | Status |
|---|---|---|---|
| <…> | <…> | <…> | <open / fixed / accepted by whom> |

**Remaining gaps:** <untested behavior, missing access, or unsupported environment>

**Release / recovery criteria:** <what permits rollout, what stops it, and rollback or roll-forward action>

**Required evidence still missing or failed:** <affected behavior, why release is blocked, resolver/next action; any authorized exception and its owner>

**Decision:** <pending or actual authorized decision; do not infer approval from test success>
