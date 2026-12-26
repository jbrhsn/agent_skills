# The facts list

Contents: [Lines](#lines) · [Getting the facts](#getting-the-facts) · [How much](#how-much) · [Mermaid](#mermaid) · [What the check compares](#what-the-check-compares)

`NAME.facts` sits beside `NAME.html`. It is short, a person can read it, and it is the only place where the check learns what is true.

## Lines

```
question: What happens after you enter your PIN?     # the title, or close to it
shop = Shop's phone                                   # short name = words on the page
bank > shop : ₹120 received | bank guide, page 4      # arrow : words on it | source
shop <> stock                                         # both ways
router - switch                                       # joined, no direction
? bank > email : receipt                              # not known: must look uncertain
thing: rim, valve = Safety plug                       # parts without links
step 1: shop, bank > shop "The shop hears it first."  # names and links, then one spoken sentence
```

- One link per line. Two different links between the same two things are two lines, each with its own words.
- What moves is the line, not a thing. Air, money, water, data and messages travel along arrows: `sea > land : cool wind`, not a box called "cool wind". Draw a thing only for what stays, sends or receives.
- Names are compared loosely: `Payer phone`, `payer-phone` and `payer phone` are the same.
- A comment starts with `#` at the start of a line, or after two spaces.
- A step names what is new or what is talked about. Naming a link also counts for the things at its ends.

## Getting the facts

1. From the user's words, files or code. Quote the place after `|`.
2. From a source you read. Name it. A page you only saw in search results is not read; say so.
3. Common knowledge, such as water boiling into steam. Write `| common knowledge`.
4. None of these: put `?` in front, or ask. Do not fill the hole with what is usual. "Most systems have a queue here" is a guess about this one.

Ask about the missing link that changes the answer. Mark the ones that do not.

Check directions with a full sentence for each line: "bank tells shop". If the arrow shows who asks and the reader expects where data goes, put the word on the arrow: "asks for", "sends". Use one meaning for arrows in the whole diagram; if there are two, such as data and money, give them two looks and a key.

## How much

- Keep a thing only when the question cannot be answered without it.
- More than about nine things, or fifteen links: group them (`Payment services` instead of four boxes), split into an overview and a detail, or show it in steps.
- A link that everybody assumes, or that is the same everywhere ("all services write logs"), is one sentence below the picture, not twelve arrows.

## Mermaid

Save the text as `NAME.mmd` beside the page, or put it in `NAME.facts`. Flowcharts, sequence and state diagrams are read as facts; colours and layout are ignored. Then draw the subject, not the Mermaid boxes. With both files, `NAME.facts` decides. Shorter words are fine, a missing step or arrow is not. Dead ends, endless loops and cases that the chart does not answer are not yours to fill: draw what is there and name the gaps to the user. Write a `.facts` file instead when you need steps.

## What the check compares

Missing thing or line, a line or thing nobody listed, reversed arrow, one head or two, an uncertain link drawn as certain, words that differ, step names that do not exist. It cannot know whether the list itself is true. That is your job, with the sources.

A detail that is only scenery needs no name tag and no line in the list: clouds, ground, a table.
