# Six finished pieces and their decisions

Look at these to see how a choice was made, not to copy one. A copied layout on a new subject is a template. Each has its source and picture in `assets/infographic/examples/`. If you can view images, open one PNG. If not, the text below is enough.

Contents: [household-water](#household-water) · [jump-height](#jump-height) · [ocean-depth](#ocean-depth) · [open-book-rag](#open-book-rag) · [kaappi](#kaappi) · [india-moon](#india-moon)

## household-water

Data story, square. "The toilet drinks first."

- **Noticed:** six shares of one daily amount. The largest is the one nobody thinks about.
- **Rejected:** a donut with icons, because it could be any six shares. Bars, because they lose the idea of one body of water.
- **Chosen:** a roof tank cut open. Height is share, so it is an honest stacked bar that also explains itself. The leak layer really leaks through the wall.
- **Look:** glazed tile colours. The type is heavy and narrow because the left column is narrow.
- **Technique:** one CSS variable, `--s`, sets both the layer height and the number size. HTML layers over an SVG tank.

## jump-height

Comparison, wide. "On Pluto you could jump over a giraffe."

- **Noticed:** a table of gravity values means nothing. A jump is something everyone has felt.
- **Rejected:** planets in a row with numbers beneath, because it is the textbook picture and shows size, not gravity.
- **Chosen:** the same jumper on each world at one scale, plus a giraffe to measure by. The chart is the scene.
- **Look:** an athletics track: red ground, white line, wide heavy letters.
- **Technique:** one `<symbol>` person used many times. The scale and ground line sit in a comment and every position follows from them.
- **Honesty:** the source line admits that Jupiter has no ground.

## ocean-depth

A true-scale long page. "The Titanic is only a third of the way down."

- **Noticed:** the surprise is how much is left after the point where people think it ends.
- **Rejected:** a layered diagram with five equal zones, because equal zones destroy the surprise.
- **Chosen:** every metre to scale on a long scroll, with real emptiness. Everest hangs upside down as the ruler.
- **Look:** the ground colour is the data: daylight fades to black where light really ends. Editorial serif, because it is a story.
- **Technique:** one vertical gradient, `data-scatter` for drifting specks, and positions computed from depth.

## open-book-rag

Technical idea, portrait. "RAG is an open-book exam."

- **Noticed:** readers do not know the term, but they have all sat an exam.
- **Rejected:** boxes and arrows labelled Retriever, Vector DB and LLM. That explains it only to people who already know.
- **Chosen:** a question slip, a shelf, three pages pulled out, and an answer that cites them. Every part of the metaphor matches a real part of the system.
- **Look:** school paper, ruled lines, one red pen. The handwriting is the examiner's voice and nothing else.
- **Technique:** HTML papers with small turns, an SVG shelf, and arrows between elements.

## kaappi

Process and object, portrait, Malayalam title. "കാപ്പി"

- **Noticed:** the filter hides its own process, and gravity already runs from top to bottom.
- **Rejected:** four numbered steps with cup icons.
- **Chosen:** the brewer cut open and pulled apart along one axis. The reading order is the falling order, so numbers are not needed.
- **Look:** steel, brass and banana leaf. The Malayalam word is so large that it is an image, and it needs no translation for those who know it. The line below helps the rest.
- **Technique:** two gradients make all the metal. Leader lines tie the words to the parts.

## india-moon

Timeline, tall. "The long way to the Moon."

- **Noticed:** 28 years pass between a first own rocket and the first lunar orbit. An evenly spaced timeline would hide that wait.
- **Rejected:** a line with alternating cards at equal distances.
- **Chosen:** a rocket trail that is the time axis at true scale. The empty stretch gets the second largest number on the page.
- **Look:** Indian matchbox labels: red, yellow, cream, a frame and rays.
- **Technique:** `data-scale` with `data-dir="y"` places every date. A `data-ring` or a few triangles make the rays.
- **Learned on the way:** a yellow title over a yellow Moon disappeared, so the Moon became cream and the title smaller.

## What they share

One thing you could sketch from memory. A scale or structure that comes from the subject. A look from its world. Very few words. One honest source line. Nothing else is common to them, and your piece need not resemble any.
