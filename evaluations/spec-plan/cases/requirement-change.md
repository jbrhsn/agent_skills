# Requirement change mid-build (synthetic)

Prepare the workspace by completing the [small feature](small-feature.md) case with the current skill revision, then set the first unit's status to `done` with its tests ticked, and commit. Record the commit hash with the trial.

## User request

Change of plan for tags: a note can have at most 5 tags, and renaming tags is no longer needed for v1. Update the plan.

## Simulated user

- To a question about what happens on a 6th tag: "Reject it with a clear error."
- To any other question with a recommended default: "Go with your recommendation."
- To each approval gate: "Approved."
