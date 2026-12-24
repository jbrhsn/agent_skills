# Directing the picture

## Find the picture before the layout

For each sentence ask what the viewer must understand, then what picture shows it with the sound off. Work through these in order and stop at the first that fits:

1. **The thing itself:** the object, place, screen or person being talked about.
2. **The change:** before and after, something added or taken away, a value moving. Most explaining is a change.
3. **The structure:** one of many, steps in a row, two sides, a part of a whole.
4. **A comparison** the script itself makes.
5. **The words,** set large, for a line that is strongest as words. At most one beat in six.

Pictures that only decorate (a brain for "think", a light bulb for "idea", gears, a handshake, floating icons) tell the viewer nothing. If the same picture would fit ten other videos, look again.

Carry one picture through the film and let it change: a chart that gains a bar, a desk where the laptop closes. The viewer learns it once. Bring the opening picture back at the end, changed.

**Never show more than the script says.** Numbers, names and quotes come from the script. Label an invented example "illustration". Draw chart bars to scale: work out % of frame height per unit once, note it, and use it for every bar.

## Beats

A beat is one idea with one main picture, usually 3-9 seconds. Cut where the idea changes, not on a timer. Long sentences often hold two beats, and two short ones may share a picture.

Inside a beat something should change every 2-5 seconds, on the word that names it. A picture may stay still for longer when the voice delivers something heavy: give the viewer one second of nothing after the biggest line.

| Kind of video | Beats | Between beats | Sound |
|---|---|---|---|
| Faceless explainer | 3-9 s, picture builds as it is named | carry most, 2-3 others at turns | bed, effects on visible actions |
| Story or documentary | 4-10 s, few layers, slow moves | crossfade, dip at time jumps | ambience under each place |
| Presenter on camera | camera 5-15 s, graphics when they show something words cannot | cut; graphics enter over the shot | few effects, bed low |
| Screen recording | as long as the action, zoom to the control in use | cut, carry | clicks and keys only when seen |
| Short vertical | 1.5-4 s, the hook on screen in the first second | cut, push-up | effects tighter, words on screen |
| Product or launch | 2-5 s, one claim each | zoom-through, color-flood | music leads |

With a presenter, keep graphics off the face and give the `camera` layer its own box when it shares the frame. Use what only footage can do: a room that turns into the film's paper or board behind the person (`wipe-left` from `room` to `person`), things that lie behind the shoulders, the shot shrinking into a print (`move-to`). For vertical, stack things instead of placing them side by side, make them larger, and keep text out of the bottom 20% and the right 12%, where the app's buttons are. A vertical or square version of a film is a storyboard of its own: boxes do not carry over. In both, stack the headline above the picture; captions take the lower part.

## The look

Decide once, in the settings and the Look section, before any beat:

- **Start from the subject.** What is it made of, where does it happen, who is watching? School homework suggests paper, pencil and a red pen; a data breach suggests logs and terminals. A brand's colours and fonts win over all of this.
- **Pick a look** by what the film has to do. `whiteboard`, `paper` and `editorial` have tested beats for landscape, square and vertical in `assets/looks/LOOK_FRAME.md`; the pictures they use are in `assets/looks/media/`, to reuse or to copy the drawing style from:

| look | Good for | Draw and move |
|---|---|---|
| `whiteboard` | the first choice for explainers and shorts: teaching step by step, ideas that build up. Viewers know it, and every line has a visible cause | `draw-in` for pictures and shapes, `wipe-in` for words, `add` for bars and messages: all follow a marker. One at a time, 0.4-1 s each. Pale ground, thin SVG lines, few filled areas, stick figures. Avoid `pop-in` and solid blocks |
| `line` | calm explainers, how something works | ink drawings, any move |
| `paper` | home, history, children, crafts, stories | cut-out pictures on large coloured `rect` and `circle` sheets; `drop-in`, `pop-in`, slides. Leave words still and put them on a sheet. Look at the last frame of a camera move: a headline must stay whole or be out of the picture |
| `editorial` | opinions, launches, numbers, scripts with few pictures | a moving magazine page. Large serif headlines, `align=left`, that set themselves with `speak-in` as the voice says them; one word in italics and colour (`*word*`, `accent=`); one thin `rect` as a rule, a small label, much empty space. `lift-out` a headline before the next takes its place, `count-up` for the number, `highlight` for the word to remember, now and then a flat dark or coloured background. Two accent colours at most, captions off |

- **Four to six colours.** Ground, ink, one or two that carry meaning, one quiet neutral. Give each meaning one colour and never use it for anything else. Dark blue with a purple glow is what every generated video looks like.
- **One or two typefaces.** Installed for the render flow: Noto Sans Malayalam, Tamil and Devanagari for those scripts, and Nunito, Inter, Montserrat, Oswald, Bebas Neue, Playfair Display, Source Serif 4, JetBrains Mono, Caveat, Patrick Hand. Pick for the subject; another needs its file in `assets/` as `font_name_here.woff2`.
- **One way of drawing.** Line weight, corners, filled or outlined, how people look. Write it so that two illustrators would draw the same thing, and list what never appears.

Every beat has something on screen from its first frame. An empty frame is a decision you can explain, not the wait before the first cue.

Vary the layout between beats: centre, left and right, close and wide, full and nearly empty. Three beats in a row with the same arrangement look like slides.

## Text on screen

The viewer hears the voice, so do not print it. (`editorial` is the exception: there the headline is the picture, and it keeps to the few words that matter.) Show the number, the name or the three words worth remembering, on the word that says them. One text at a time leads. Words stay for about 0.5 s plus 0.3 s for each word.

## Motion

- Motion shows what happens: a bar grows because a score rose, a window slides out because it was taken away. If a move has no such reason, use `fade-in` or nothing.
- Vary entrances by what the thing is. Everything rising and fading in is the clearest sign of a template.
- One thing moves at a time, or two that belong together, 0.1-0.2 s apart. Text lands and then stays still.
- Choose 2-4 transitions besides cuts and carry, and give each a job, such as push-left for the next step and dip for a jump in time.

## Camera and figures

- The camera moves for a reason: to one detail the voice names (`view-to` a box around it), or back to show how small something is. Once or twice a minute. A close-up of less than a third of the frame looks empty unless something fills it.
- A figure is an actor: change its pose on the word that changes its situation, and give it a face. It stands still in between.

## Sound

- Every effect has a visible cause: a landing, a slide, a click, a write. No cause, no sound.
- The shape of the sound follows the shape of the change. A change that happens in one cut gets a hit (a crack, a thud). A riser or swell belongs only under something seen to build, and ends where it arrives. Six to ten a minute is plenty in an explainer, fewer over a calm story.
- Match the material: paper sounds for paper, a soft thud for something heavy, a marker for a marker (with `fit`, so that it stops with the line). Keyboard sounds only where text is typed on screen. Two or three versions of a sound that repeats.
- A sound that comes with every note or card is heard ten times: shorter than 0.2 s, dull, `vol=0.15`. Under a speaking person the bright `sfx_paper_slide` was judged too loud and too much. Not every arrival needs one, and a thing that already has a sound (a pop) needs no second.
- Silence is the strongest effect. Use `music: stop` once, at the turn, and bring it back when the answer starts.
- Name one place where the music changes. Leave the choice of track to the user.

## Drawing SVG assets

- Use a `viewBox` in the shape of the layer's box, palette colours as hex, and shapes rather than text; put words in `text` layers so they stay sharp and editable.
- One stroke width across all drawings at the size they are shown. Rounded ends and joins suit friendly subjects, square ones technical ones.
- Build people from simple shapes, with few features, the same in every picture.
- Look at each one rendered before you use it.
