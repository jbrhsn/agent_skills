# Select verification from the changed contract

Use for acceptance/check selection and failed or unavailable evidence. Reuse repository tooling; no universal test harness, test count, or JSON output is required.

1. Name the changed behavior and owning boundary. Done when a specific input/action and expected output/effect are identified.
2. Select matching rows below. Done when checks cover the affected contract and plausible incorrect behavior, including relevant failure paths.
3. Locate the owning package's commands and fixtures. Done when checks are runnable or labeled proposed/unavailable with the exact missing prerequisite. Inspect configuration before inventing a command.
4. Run permitted checks. Done when actual results and revision/environment are recorded; establish before/after regression evidence for a reproducible repair when practical.
5. Classify remaining failures. Done when each is a regression to repair, an evidenced baseline failure, an environment limitation, or an unresolved cause. Do not weaken an assertion to make the suite pass.

| Changed property | Evidence to obtain | Plausible inadequate check |
|---|---|---|
| Pure parsing/formatting/calculation | Exact output for typical, rejected, and relevant boundary inputs; preserve adjacent valid behavior | Only checking that no exception occurred |
| Authorization/data visibility | Direct allowed and forbidden requests at the owning boundary; assert returned data and stored effects | A hidden button or a mocked permission result |
| Durable effects/retries/concurrency | Stored invariant; replay/competing attempts and interrupted responses when those paths are affected | One successful response or a mock called once |
| Async UI/lifecycle/cancellation | Controlled completion order, identity/lifetime changes, cleanup and resulting visible state | A sleep or only an in-order response |
| Serialization/packaging/runtime | Actual round trip or emitted artifact loaded in supported runtime/module modes | Type checking alone |
| Migration/compatibility | Representative existing data, retained clients, intended upgrade sequence and recovery/reconciliation | Only an empty new database |
| Platform/native behavior | Device/native boundary evidence for affected permissions, storage, linking or lifecycle | A JavaScript mock presented as native proof |
| Optimization | Equivalent workload and full results, baseline and revised measurements with environment/noise stated | Faster code that drops records or a single anecdotal timing |

## Worked decisions

**Formatter repair:** Contract says only a missing value renders a placeholder. Test `None`, zero, false, empty text, and ordinary text using exact expected outputs. A truthiness branch may hide several valid values. A load test adds no evidence for this contract.

**Duplicate mutation:** A response assertion cannot distinguish one durable effect from two. Use the local datastore, repeat the same authorized operation, simulate a lost response after commit, and inspect durable state. Add simultaneous attempts if concurrency is in scope. If the real boundary is unavailable, a fake may test orchestration but the durable guarantee remains unverified.

**Low-impact edit:** For a label/style change with no changed behavior, use the relevant existing build or direct UI check. Do not add a new test framework just to satisfy this guide.

## Failure and completion

After a failed check, inspect its diagnostic and change the cause or the next distinguishing experiment before rerunning. Do not repeat identical runs as proof of repair. Controlled repetitions used to measure flakiness must have a stated trial budget and record all outcomes. If no new evidence or permitted repair is available, stop the affected loop and report the failing property and missing input/access; continue independent work.

Use a compact report: outcome and actual changed paths/findings; commands with passed/failed/not-run status and meaningful evidence; baseline failures separately; limitations and next required action. For example: “Parser fixed; local boundary tests passed. Database replay check not run: local datastore unavailable. Durable replay safety remains unverified.” This is incomplete verification, not a completed integration pass.
