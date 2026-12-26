# From script to scenes

Contents: [Only a topic](#only-a-topic) · [Cut into scenes](#cut-into-scenes) · [Cut into clicks](#cut-into-clicks) · [Words on screen](#words-on-screen) · [Numbers](#numbers) · [Brand and channel](#brand-and-channel)

The script is what the viewer hears. The page is what they see at that moment. If both say the same, one of them is wasted.

## Only a topic

Write the script as a file before the page, show it to the user, and wait for their yes. A useful order:

1. **A question or a small puzzle** that a normal person has met. No greeting, no agenda.
2. **The obvious answer, and why it fails.**
3. **The real cause**, shown with one thing that can be moved.
4. **How it works inside**, step by step.
5. **What it means**: a comparison, a number, a use.
6. **The sentence to remember**, as a callback to the start.

Short spoken sentences. Everyday words; explain a term once, when the picture shows it. Three to five minutes is about 400 to 700 words. Use facts you are sure of, and list them for the user to check. For recent or disputed facts, look them up or leave them out.

Write `## Heading` lines between parts; they are not spoken and are not numbered.

## Cut into scenes

A new scene starts when the *place or object on screen* must change, not when a paragraph ends. Two paragraphs about one pot are one scene with several clicks. A sentence that turns everything around deserves its own scene.

For each scene write: the claim in six words, the main picture, what moves. If you cannot name a picture, the lines belong to a neighbour. If a scene needs two headlines, split it.

Vary the rhythm: demo, calm picture, close-up, comparison, one giant word or number. Never three scenes in a row with the same arrangement.

## Cut into clicks

- One click per thought, about every 5 to 15 seconds of speech. Two to five clicks in most scenes.
- The click comes *with* the word. So the picture for a sentence appears at that sentence, not before: an answer on screen early kills the question.
- The viewer needs a moment after a surprise. Give it its own click and nothing else.
- Not every line needs a click. Group lines in `data-lines="4-6 | 7"`.

## Words on screen

- The headline is the claim, not the topic: "Air decides when water boils", not "Boiling point".
- Three to eight words. Labels one to four, next to the thing they name.
- Quotes, definitions and code are the exception; reveal them line by line.
- Keep the user's language and spelling. Keep names and terms exactly.
- Remove: "Introduction", "Key takeaways", "Thank you", section numbers, the page's own title on each scene.

## Numbers

- Show a number as a quantity: a length, a crowd, a level, a distance. The digits are the label.
- Every number is in the script, given by the user, or calculated from those by a formula you can name. The build lists the others.
- A slider that goes through values between known points uses the formula, or shows only the known points (`step` on the input).

## Brand and channel

If the user has a brand file or an earlier page, take colours, fonts and logo from it and let the subject decide the pictures. If they have a series, keep three things the same (type, one colour, how scenes change) and let the rest follow the topic. Ask where the webcam and subtitles sit only if they mention one; then set `data-keep`. A Short always has buttons over it: see step 4 of SKILL.md.
