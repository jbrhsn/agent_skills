# Formats: how the picture is arranged

A **format** is the arrangement, a **kind of idea** (`references/thumbnail_ideas.md`) is the tension in it. One without the other is empty: "versus" says how, "the same salary, one jar empty" says why anybody looks.

**No format makes a video succeed.** Across 3,559 videos of 147 channels, sorted by title, how-to, versus, hot take, before and after, mystery and the rest all came to about the usual views of their channel (0.92 to 1.30 times). And when 12 strong hits of small channels were laid beside ordinary videos of the same channels, most looked alike. So choose the format that asks the viewer's question best, and give the three options three different formats.

`assets/thumbnail/formats/formats.jpg` shows one of each, with its file beside it; `drawn.html` is a scene drawn with a pen. **The wooden mannequin there holds the place of a person.** Copy the arrangement, never the subject or the words.

| `format:` | The viewer asks | Take it when | Leave it when | Words |
|---|---|---|---|---|
| `face` | What does this person know? | advice, opinion, a course, a person viewers know | the subject is an event or a thing | a stand, 2 to 5 words: DON'T [WHAT ALL DO] |
| `reaction` | What causes that? | one real surprise that can be shown | the cause is not in the picture | the cause or one number |
| `how-to` | Can I get that too? | the result can be seen | the result is invisible | what falls away: ONE TOOL, 20 MIN |
| `tier-list` | Where is mine, do I agree? | things viewers know and quarrel about | fewer than six things, or unknown ones | the one placing nobody expects: $300 IN F? |
| `versus` | Which one wins? | a real choice, both sides known | the answer is "it depends" | the two prices or names; a verdict without the winner |
| `hot-take` | Is that true? | a view the video defends with evidence | the honest answer is "partly"; it accuses someone | [THING] IS [VERDICT], with `?` if the video softens it |
| `before-after` | How did it get there? | a change that is seen at once | the difference must be explained | times or numbers: DAY 1, DAY 90 |
| `unboxing` | What is in it, was it worth it? | new, rare, costly, hidden; also a file, a contract, a purse | an ordinary thing, nothing hidden | price, count or age |
| `mystery` | What happened? | a search with an answer, or an honest "nobody knows" | the answer is dull | one exact question or clue: LAST SEEN HERE |
| `day` | What is it really like? | a job, place or routine; also "24 hours of a [thing]" | the role is vague | role and place, or the hard moment: AWAKE AT 3 AM |
| `steps` | How far does it go? | one thing at 3 or 4 levels: price, effort, time, setting | the levels look alike | the levels themselves |
| `showcase` | How was that made? | the video makes something that can be seen: designs, clips, meals, a finished program | the results look ordinary | the tool, the price or the time: ONE PHONE |
| `quote` | How can they say that? | a guest or witness with one surprising sentence, in an interview or a podcast | nobody says anything bold; several guests at once | the sentence, 4 to 8 words, one of them painted over; the name small |
| `diagram` | Where does it break, what is in the middle? | explaining how something works, technology, science | the parts can be shown for real | a claim or a contradiction, and one short word in each box |
| `poster` | What does that mean for me? | a feeling, a habit, a thought; essays and stories | the subject is a thing or a tool | none, or two |
| `chat` | How does this end? | an exchange with a rule, a trap or an answer far too sure of itself; talks with a machine, a scammer, a shop | nobody risks anything ("are we friends?"); the exchange never happened | two bubbles of 1 to 5 words |
| `free` | | the idea needs none of these: one thing alone, a crowd with one odd one, a map | | |

## How to build each

- **face:** head and shoulders at one side, face 40 to 50% of the height, words on the empty side, one word in the accent colour. A calm face is fine; it must fit the message.
- **reaction:** the cause at least as large as the face, the eyes or a hand towards it. A real expression from the video, never the open mouth by habit.
- **how-to:** the finished thing at 50 to 70% of the picture, from its best side. Not the first step, not the logo of a tool.
- **tier-list:** `<tiers>`, 3 or 4 rows, at most 8 large things. One in a surprising place, or the top row still open. Rank by facts the video gives, never by what will rise in price.
- **versus:** `<panels vs="VS">`, both sides same size, angle and light, two clearly different colours. Neither side made uglier than it is. Two things on one calm ground do as well, if the difference is seen at once.
- **hot-take:** plain ground, the thing itself, the verdict in the accent colour. Against a habit or a thing, not against a person.
- **before-after:** the two numbers are enough when the title says what is measured; otherwise one short word more (TO SLEEP). `<panels main-one="2">`, the same angle and size on both sides, one thing changed. Earlier state left. Never a staged "before", also not a drawn one: the user's own first try, or a `stand-in` until it is there; an unusual result carries its real conditions.
- **unboxing:** the open box and one thing that comes out; one part stays hidden, if the video shows it.
- **mystery:** `<trail>`: two or three known points, then the gap, which is the brightest or emptiest place. A suspicion is not shown as a fact, and an unknown stays labelled unknown.
- **day:** the person at work with the one thing that proves the job; light of that hour.
- **steps:** `<panels>` with 3 or 4, each richer than the one before, the last one larger (`main-one`).

- **showcase:** `<fan>` with 3 to 5 real results from the video, large; the maker beside it, `<sticker>` for the one fact. Show the results themselves, never a mood picture *about* them. While you do not have them, draw simple ones and write `stand-in` on the tag (`<fan stand-in ..>`): the user sees the arrangement, `export` refuses to let invented results out. `note="357K views"` on the fan only for a number the video proves. Tool and tool: `<sum>`.
- **quote:** one person, the face 35 to 45% of the height, a calm ground in the channel's colour, `<mark class="brush">` on the word that turns the sentence. The words exactly as spoken: `make` looks for them in `source/`.
- **diagram:** `<flow>` with 2 to 4 boxes, one of them `hot`: the place where it breaks. Large headline above. If the boxes only list what the video covers, it is a table of contents: find the box that surprises.
- **poster:** two colours, one `<silhouette>` or symbol, and *something happens to it*: it crosses a border, is cut in two, grows out of something. A lone figure that only stands there is wallpaper. Nothing small.

- **chat:** `<chat>` and nothing else on a plain ground. The first bubble sets the rule, the second tempts fate. Real words from the video: `make` compares them with `source/`.

## Three ways to carry the words

- **A sign in the hands** (`sign.html`): `<div class="board">` with one confession or demand by hand. For the photo ask the user to hold up an *empty* piece of cardboard, so that their real fingers lie on it; put the words over it.
- **The name behind the head** (`name.html`): only for a name every viewer knows (`name:` in the brief). The head may cover the lower half of one or two letters, never a whole one, or it reads as two words. It needs the order or claim below it; alone it is a label.
- **A thing in place of a word:** the logo or the object stands in the sentence where its name would: [logo] IS FULL OF HOLES. Only with what the video really says.

## The look of a channel

Many channels keep one look through all their pictures: the same ground, typeface and one device, such as pen figures, two colours without words, a blue card with a quote, a light room with a yellow label. We laid the four strongest videos of fourteen channels beside up to four weak ones each (by eye, so only a direction):

- **The look was the same on both.** It lets regular viewers recognise the channel; it does not make them click. Keep it (`--like`, `--kit`), and spend the effort on the idea.
- The hits of two channels about tools showed **the finished results, a price, a proof**, on a light ground; their weak ones showed dark film scenes or named the subject ("Step by step", "Huge issues").
- The hits of an interview channel had **one guest and one bold sentence**; its weak ones were monthly round-ups with five or six faces.
- Channels with drawn or two-colour pictures did well when **something happened** in the scene (stairs against a lift, a young and an old self, a man walking from the dark into the light), and badly with a single figure and a prop.

- **Inside one and the same look, the concrete one won.** One channel with the same woman, glow and yellow line every time: a tool's name with STOP PROMPTING, DO THIS INSTEAD came to 188 times its usual views, with DELEGATE and no name to 0.2 times. A channel of chat pictures: a rule and a boast ("Don't use E", "Easy peasy") 122 times, "We need a friendship test" 0.6 times. A channel of science drawings: the drawing that works 15 to 191 times, a portrait with a headline 0.5 to 0.8 times.
- One hit was a plain selfie, others were empty frames, songs and adverts. **A high multiplier alone does not prove a good thumbnail;** ask whether the picture could have caused it.

If a user has no look yet, offer the three options in one typeface and one set of colours that they could keep; one option may turn ground and ink round, or be dark for a night; if they show you a channel they like, take over the kind of look, not its colours and drawings together.

## Without a person

Every format works without a face; about four in ten hits have none. In place of the feeling on a face show: a crack, a missing piece, an open door (fear); the one that breaks the pattern (surprise); a tiny person beside a huge thing (scale); an empty vessel, a falling line (loss); a covered label, a way that ends (mystery). The thing takes the place and the size that the face would have. A gauge beyond its end, or a `<stick>` figure on a channel that draws, can react as well.

## Words for a searched subject

If viewers type a name (a tool, a game, a phone), write it as `name:` in `brief.md`. It may then stand large in the picture although it is in the title, but only **with a promise beside it**: not "CLAUDE CODE" but "CLAUDE CODE for writers", not the logo alone but the logo and what it now can do. If the others on the study sheet show the name or logo, let one of your three do it as well, and ask the user for the official logo file. On such a subject most ordinary videos show the name too: it lets viewers find the video, the promise lets them choose it.
