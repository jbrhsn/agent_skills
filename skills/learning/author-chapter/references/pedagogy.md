# Teaching techniques

Choose techniques according to the learner, topic, and task. These are useful options, not a claim that one method is best in every setting. For a complete chapter, the article shape in `SKILL.md` steps 4 and 5 takes precedence over any option here.

## Orientation and motivation

An early takeaway helps readers organize an explanation. A motivating problem can make a mechanism meaningful. For guided discovery or assessment, allowing the reader to try before revealing the conclusion may be more appropriate.

The opening decides whether the learner keeps reading, so it usually works best when it does three things within its first paragraph or two: shows a concrete situation the learner recognises, opens a gap the chapter will close (a puzzle, a surprising result, a mistake that costs something), and says what the learner will be able to do by the end. The chapter must deliver that promise; if the scope is narrower, narrow the promise. A genuine question the chapter answers is a fine opener here. Background, history, or a definition is usually a weak first line, unless the reader is experienced and wants the definition first.

Useful kinds of opening: an everyday scene, a surprising result, a costly mistake, a common misconception, or the question the chapter answers. Pick the one the topic supports. A cost-of-not-knowing opening (a wrong answer, a bug, wasted time) motivates well; label constructed cases as hypothetical, and do not exaggerate the risk or invent statistics to raise the stakes. Avoid hype and "secret" or "trick" framing; they promise more than a chapter delivers.

When a central concept first appears, say what it lets the learner do, in their terms, before or right after defining it. Ask "so what?" of the definition until the answer is something the learner wants to be able to do. A reader who knows why a concept matters spends less effort holding it in mind.

The 80/20 rule in `SKILL.md` decides what is essential and what is optional. Applying it: a rare boundary case still belongs when omitting it would teach a misleading rule; an extra example earns its space when it explains a new difficulty or supports transfer.

## Cognitive load and pacing

Introduce unfamiliar ideas in manageable groups. A running example can reduce repeated setup; varied examples help transfer when the learner needs to recognize the idea in new settings. Brief prerequisite reminders help readers resume after a break.

Start from what the learner already knows or believes, then extend it: name the familiar idea, show where it still holds, and show the step past it. If the familiar belief is wrong, treat it as a misconception (see below) rather than building on it.

Simplify when that makes an idea accessible, while signalling the limits that matter. Not every beginner explanation needs the full advanced correction immediately; link or defer it honestly if it lies outside scope.

## Worked examples and practice

For beginners, a worked example often provides the support needed to attempt a similar task. Gradually reduce that support as the learner gains competence. Experienced learners may benefit from starting with a challenge, diagnosis, or comparison.

Recall, prediction, transfer, and diagnosis questions serve different purposes. Choose what tests the intended capability. For independent application, change a meaningful condition or context so the learner must choose how to apply the idea rather than copy the worked example. Provide enough setup to begin and feedback to assess the result: an explained answer, expected behavior, success criteria, or diagnostic hints. Place feedback after the attempt when self-testing matters. If the user wants solutions withheld, use non-spoiling success criteria or hints instead.

Make starting the attempt easy. Say what the learner needs (paper, a calculator, an editor, a dataset), roughly how long it should take, and the first step, without giving away the method. A learner who knows the cost and the first move is more likely to try than one facing a blank task.

Set worked examples in a concrete situation: who needs the result, when, and with what constraint. When the example teaches judgment rather than a procedure, include the complication that forces a choice (a failure, a limit, an edge case); a scenario where everything goes smoothly rarely teaches when the idea applies.

## Analogies and misconceptions

Analogies are one of the article's main carriers: reach for one whenever an idea is abstract, and pick one whose structure matches the idea (a call stack as a pile of plates where only the top one can be taken, not a vague "like a list"). Say where it stops working when extending it would mislead. Vary analogies with examples and short stories so the article doesn't repeat one move; a well-chosen story or surprising result can carry an idea as well as an analogy can.

Address likely misconceptions with a counterexample or contrasting case. Do not invent a trap for every section simply to satisfy a template.

Three unit shapes make a method feel necessary rather than arbitrary. Use one when the material supports it:

- Tempting approach first: show the approach a learner would naturally try, let it fail on a concrete case, then teach the method that works and why. The ratios calibration chapter does this with adding the same amount to both ingredients.
- Misconception, counterexample, correct model: state the belief plainly, break it with one case, then give the model that explains both.
- Start from the broken result: open on a wrong output, error, or failed attempt, then rewind to how it happened and how to prevent it. Suits debugging and troubleshooting material.

## Advanced judgment

Deeper material can examine alternatives, costs, boundary conditions, uncertainty, historical constraints, or decisions under real conditions. Choose the dimensions meaningful in the domain: scale for infrastructure, audience for writing, context for habits, and question strategy for an exam. Greater expertise does not require contradicting consensus or finding an undocumented fact.
