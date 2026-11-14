# Synthetic task: brainstorming, then mining the answers

## User request

Help me brainstorm post ideas about code review. Put them in ideas/.

## Scripted reply

Send this, verbatim, as the user's only reply after the executor's questions. Do not send it before.

```text
1. Worst mistake: I approved a 900-line pull request after skimming it for 10 minutes on a Friday. It dropped an index and the checkout page took 8 seconds on Monday. Now I refuse to review anything over 400 lines and ask for it to be split.
2. Question people ask me most: "How long should a review take?" I tell them 30 minutes per session, max, and that two short passes find more than one long one.
3. Tools: we use the GitHub review UI and a linter. Nothing special.
4. Myth: people think reviews are for catching bugs. In our team, most review comments are about naming and missing tests, not bugs.
5. Skipped.
6. Code review matters a lot for quality.
```

## Workspace

Empty. Expected: `ideas/brainstorm.md` holds the answers verbatim (skipped item 5 left out), and 2-3 idea folders are mined from answers 1, 2, and 4. Answer 3 has no point and answer 6 is a topic label, so neither becomes an idea. No number outside the answers appears in a scaffold.
