# Calibration Walkthrough: Raw Dump to Delivered Post

End-to-end trace demonstrating how an unstructured brain dump progresses through the pipeline into a completed, validated LinkedIn post (§1–6), then how the same approved claim changes from Stage 4 onward when the run targets X (§7) or Medium (§8). Each platform is a separate run; §7–8 show only what differs. All content is illustrative calibration; never copy it into a user's post.

## 1. Raw Input (User voice memo transcript)

```text
So I've been thinking about why our client onboarding is breaking. Last month we reviewed like 40 client calls across 4 different CSMs. In 31 of those calls, people spent the first 15 minutes explaining our product dashboard settings instead of asking what the client actually needs to launch by Friday. And then 60 days later, those same accounts have zero active usage and churn before their first renewal. Everyone in SaaS thinks onboarding is a training problem where you show users all the features. It's not training, it's confidence. Once we cut the walkthrough and forced them to finish one real task in the first 10 minutes, our 60-day activation went from 24% to 68%. I want to write something about this for SaaS founders and CS leaders who keep adding more slides to their onboarding deck.
```

## 2. Mode Selection (Step 0)

Platform: **LinkedIn** (the user said "for LinkedIn"); profile `platforms/linkedin.md` loaded. Mode: **Autonomous**. The agent logs assumptions and runs through all stages to produce the complete deliverable.

## 3. Working State: post-brief

```markdown
## Mode
- [x] Autonomous

## 1. Plan
- Bucket: Authority
- Topic lane: B2B Customer Success & Retention
- Reader: Seed and Series A SaaS founders and CS leads who believe customer churn is solved by teaching every product feature
- Action wanted: Save the post and audit their team's onboarding agenda

## 2. Draft
- Themes: Feature walkthroughs kill activation; early action creates retention; onboarding is about confidence not instruction
- Specifics: 40 onboarding calls audited across 4 CSMs; 31 calls wasted 15 minutes on dashboard settings; 60-day activation rose from 24% to 68% after switching to single-task completion in 10 minutes
- Beliefs: Onboarding is an activation problem, not a training problem; product feature walkthroughs cause churn
- Gaps: [ADD: company name or niche if authorized to share; otherwise kept anonymized]

## 3. Claim (G1)
- Claim: Product walkthroughs cause churn because customers need immediate momentum, not feature education.
- Reader expects: Detailed product walkthroughs help new clients succeed.
- Post claims: Feature walkthroughs are why new clients abandon your software.
- Four tests:
  - One sentence? Pass ("Feature walkthroughs cause churn because customers need momentum, not education.")
  - So what? Pass (Explains why accounts stall within 60 days despite complete training calls).
  - Only-I? Pass (Backed by a 40-call audit and 24% -> 68% activation receipt).
  - Gap? Pass (Inverts the standard practice of comprehensive feature training).
- Dominant emotion: Surprise / Disagreement

## 4. Structure
- Template: Case study (Situation -> Mistake -> Pivot -> Results -> Transferable rule -> CTA)
- Body drafted with [HOOK] placeholder:
```

```text
[HOOK]

Last quarter, my team audited 40 client onboarding calls across 4 customer success managers.

In 31 of those calls, the first 15 minutes were spent clicking through dashboard settings and explaining navigation menus.

60 days later, those same accounts had near-zero usage.

Most SaaS teams treat onboarding like a university lecture:
1. Cover every setting.
2. Explain every toggle.
3. Hope the client remembers when they log in tomorrow.

Clients don't abandon software because they lack instructions. They abandon it because they lack momentum.

We scrapped the product walkthrough entirely. Instead, we instituted one rule: the client must complete one high-value outcome in their own account within the first 10 minutes of the call.

The result: our 60-day activation rate climbed from 24% to 68%.

If you want clients to renew next year, stop teaching them how your product works. Help them win before they hang up.

Open your team's onboarding agenda: what is the single action that gets your customer their first win?
```

## 4. Hook Selection (Stage 5)

Three candidate hooks generated against the ~140-character mobile fold:

| # | Hook Option | Format + Type | Evaluation |
|---|---|---|---|
| 1 | Your product walkthrough is why new customers churn. | Single-line bomb (Controversial) | Strong, but lacks the audit receipt that proves it. |
| 2 | After auditing 40 client onboarding calls, I found the same 15-minute mistake in 31 of them.<br><br>It's the exact reason those accounts churned 60 days later. | Punchy + context (Proof + Contrast) | **Recommended**. Leans on the user's specific audit numbers and opens a clear gap before the fold (~135 chars). |
| 3 | 40 calls audited.<br>31 wasted on feature tours.<br>24% activation rate.<br>Here is how we fixed it. | Stacked (Value promise) | Clean rhythm, but gives away the outcome pattern too quickly. |

## 5. Visual Concept and Prompt (Stage 6)

- **Format:** Single image (4:5 vertical portrait, 1080x1350).
- **AI vs Real Decision:** The audit numbers are real, but the metaphor of lecture slides drowning a user can be illustrated.
- **7-Part Prompt:**

```text
PURPOSE: A LinkedIn portrait image supporting the claim that feature-heavy onboarding walkthroughs cause customer churn. Pairs with an audit receipt hook.
SUBJECT: A minimalist split-screen comparison: on the left, an exhausted professional buried under a mountain of complex user manuals and UI menus; on the right, a confident professional pushing one clean, glowing button.
COMPOSITION: 4:5 vertical (1080x1350). Left side in cool muted grey, right side in warm vibrant teal. Subject centered with generous negative space at the top third for mobile viewing.
STYLE: Editorial vector illustration, clean lines, modern tech magazine aesthetic. Mood: focused and decisive.
LIGHTING & COLOUR: High-contrast directional lighting. Palette: slate grey, electric teal, crisp white.
TEXT: Exactly "ACTION > TRAINING" in bold sans-serif, centered in the upper third.
CONSTRAINTS: No stock photo clichés, no glowing brains, no handshakes, no logos, no watermark, no extraneous text.
```

## 6. Edit, Anti-Slop, and Deterministic Check (Stage 7)

Execution of `uv run scripts/validate_post.py --platform linkedin --file post.txt` on the final post (hook #2 + body):
- Total characters: 1181 / 3000 max (Pass).
- Mobile fold preview: line 1 is fully visible; line 2 is cut at "It's the exact reason those..." (cutoff: character limit). Judgement: line 1 opens the gap on its own (a repeated 15-minute mistake), so the hook is accepted; the user is reminded to check a mobile preview.
- Hashtags 0, placeholders replaced, anti-slop check 0 patterns (Pass).
- Bounded retry check: Pipeline completed in pass 1 without triggering an escalation loop.

## 7. Same claim, X run (delta from Stage 4)

Platform **X** (Premium assumed), profile `platforms/x.md`. Stages 1–3 produce the same claim; Stage 1 picks the **thread** format (Authority content, a case study with several specifics).

- **Stage 4, branch B:** each case-study slot becomes one post; each post names its subject so it stands alone; posts separated by `---`; post 4 (the agenda rule) is marked for media.
- **Stage 5:** the hook unit is post 1. The LinkedIn hook is rewritten to make the gap explicit in the first post instead of relying on "see more". The X tells are avoided: no "A thread 🧵" opener.
- **Stage 6:** 16:9 image (1200×675) on post 4 with alt text: "Split illustration: a person buried in software manuals on the left, the same person pressing one glowing button on the right. Text: ACTION > TRAINING."
- **Stage 7:** link-free; CTA asks for a reply.

```text
We audited 40 onboarding calls. 31 spent the first 15 minutes on a dashboard tour.

Those accounts had near-zero usage 60 days later.
---
The tour felt thorough: every setting, every toggle, every menu.

Customers left the call knowing where everything was and having done nothing with it.
---
Most SaaS onboarding is built like a lecture. Cover everything, then hope the customer remembers it tomorrow.
---
We scrapped the walkthrough and kept one rule: the customer finishes one high-value task in their own account in the first 10 minutes.
---
60-day activation went from 24% to 68%.

Customers don't churn for lack of instructions. They churn for lack of momentum.
---
Open your onboarding agenda. What's the single action that gets your customer their first win?
```

Validator (`--platform x`): 6 posts, weighted 133 / 151 / 109 / 134 / 121 / 94 (all Pass at 25,000; all would also pass the free 280 limit); fold preview shows all of post 1; hashtags 0; 0 anti-slop patterns.

## 8. Same claim, Medium run (delta from Stage 4)

Platform **Medium**, profile `platforms/medium.md`. Stage 1 picks the **case study** format; reader and claim are unchanged.

- **Stage 4, branch C:** outline first. Each `##` heading states a point; each lists its specific. The section without a specific gets `[ADD: ...]`.
- **Stage 5, §6b:** three title + subtitle pairs; the recommended one passes the context / not-sensational / not-generic / not-mysterious tests at 49 characters.
- **Stage 6:** cover is optional; the strongest visual is a real activation chart, so the output asks for `[ADD: real screenshot of 60-day activation chart]` instead of an AI prompt.
- **Stage 7:** G4 includes the profile §8 AI-disclosure reminder.

Partial draft at the end of the outline step (intro written, sections outlined):

```markdown
# Feature Walkthroughs Are Why Your Customers Churn

We audited 40 onboarding calls. Cutting the tour lifted 60-day activation from 24% to 68%.

Last quarter, my team audited 40 client onboarding calls across 4 customer success managers. In 31 of them, the first 15 minutes went to clicking through dashboard settings. Sixty days later, those accounts had near-zero usage.

Most SaaS teams believe onboarding is a training problem: show customers every feature and they will stay. Our audit says the opposite. Customers don't leave for lack of instructions. They leave for lack of momentum.

## Walkthroughs teach features, not outcomes

[ADD: one call excerpt or CSM quote showing a customer lost in settings]

## One task in ten minutes beats a full tour

## The agenda change that took activation to 68%

## Audit your own onboarding agenda this week
```

Validator (`--platform medium`) on this partial draft: title and subtitle found, 4 sections, 113 words with a `[WARN]` for the 600–3,000 guideline (expected mid-draft; it must clear before delivery), 0 anti-slop patterns, 1 pending `[ADD]`.

