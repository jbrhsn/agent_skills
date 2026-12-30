# Reviewing a plan

"What's wrong with it?", "is this good?" and "critique" are reviews: read, answer in chat, change nothing of theirs. "Improve", "fix" and "rewrite" mean that you change the plan.

Fill in a working sheet, let the script check it, then write the answer from it. The sheet is `review.json` in a temporary folder, never beside the user's plan.

## 1. Fill in the sheet, in this order

```json
{
  "weeks": 6, "hours_per_week": 3,
  "plan": [
    {"item": "Bake for the street party", "week": 2, "hours": 4, "needs": ["Judge when dough is ready", "missing: ask who has allergies"]},
    {"item": "Judge when dough is ready", "week": 5, "hours": 2, "needs": []}
  ],
  "facts": [{"statement": "Dough must rise for 24 hours", "right": false, "finding": "...", "source": "https://..."}],
  "points": {"relevance": "...", "missing": "...", "proof": "...", "early_result": "...", "strengths": "..."},
  "findings": [{"about": ["Bake for the street party", "Judge when dough is ready"], "wrong": "...", "effect": "...", "instead": "..."}],
  "better": [{"item": "Judge when dough is ready", "week": 1, "hours": 2, "needs": [], "from": []}]
}
```

1. **`plan`: order and hours.** Every topic of their plan is an item. A week with several topics becomes several items; divide its hours. For each write under `needs` what one must already be able to do or have for it: the exact name of another item, or `missing: ...` if the plan never teaches it. Leave out what this person can do already. Do this honestly, one by one: here most plans fail, and the script can only compare what you write.
2. **`facts`.** Every statement in the plan and its notes: what a tool can or cannot do, versions, costs, rules, exam codes. Look each up and give the link you opened; no page found: "not checked". Say in the finding only what the page says. `right` is true or false.
3. **`points`**, one or two sentences each:
   - `relevance`: which items would the final test, the exam or the job never ask for? Recommend cutting them, even if the user chose them; the user decides.
   - `missing`: think of the day of the test or the first week of real use. What is asked there that the plan never practises? The format, difficult cases, approval by others, real conditions such as a clock, another person or messy data.
   - `proof`: how does the learner know that a part is done, and the whole goal? "Understood" is no answer.
   - `early_result`: when does something work or get tested for the first time?
   - `strengths`: what does the person know already that shortens the way?
4. **`findings`.** What is wrong, what will happen because of it, what to do instead. Join what has one cause. `about` has the exact names of the items, the statement of a wrong fact, or `"whole plan"`.
5. **`better`**, only if order or hours change much. The same names for what stays; `from` lists the old items that went into a new one. Plan 85 to 90% of the time.

## 2. Let the script compare

```bash
uv run <skill>/scripts/review.py <temporary folder>/review.json
```

It shows what stands before the thing it needs, adds up the hours, and names every item that vanished, appeared or moved in your version without a finding. The user would not notice such a change, or not understand it. Correct the sheet until no `FIX` is left; `CHECK` needs a correction or a reason.

## 3. The answer

- The verdict in one sentence: would this plan reach the goal?
- The findings, the most harmful first, not in the order of the plan. Each has: what is wrong (quote the week or line), what will happen, what to do instead. About seven; small things in one closing line. **Everything in `findings` arrives in the answer,** also why something was moved or dropped.
- What is good and should stay, in one or two sentences.
- The better version as the table the script printed. Dates and weeks in the text must agree with it.
- What you could not check.

Then offer to make the changed plan. For "improve", go on with step 2 of `SKILL.md` and take `better` as the start.
