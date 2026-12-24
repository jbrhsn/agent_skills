# Screen recordings

- **Private things first.** Look at the picture `activity` makes and at every clip. Cut those seconds out, `--crop` to the part that is needed, or `--blur "x y w h@2-5"` (box in % of the whole recording, seconds of the recording). Blur is the last choice: cropping looks better and cannot leak. Other people's names, faces and pictures count too.
- **Never the whole screen.** Text on a screen is unreadable in a film. Crop to the window, better to the part in use. The clip's shape is printed (`shape 1.78`); give its box in the storyboard the same shape. In a landscape frame a clip of shape 1.78 gets a box with the same number for width and height, such as `14 13 72 72`.
- **Only what happens.** `activity` lists the stretches with changes and where. Waiting goes; typing plays at `--speed` 1.3-2, scrolling 2-4. Nothing that must be read goes faster than 1.
- **Lead the eye:** `view-to` the control on the word that names it, one move every few seconds, then stand still. One arrow or frame, not both.
- **Give it a place** in the film's world: a paper print on the board, a window on a coloured ground. Not a screenshot with a glow.
- **Time it by the end.** The result must appear on its word. Count back from there: length of the beat times speed is the length to take from the recording.
- **Recording only, with a voice:** the recording is the film. Put it in as clips, one for each step the voice names, and let `same` layers and zooms connect them. Recording without any voice: read `references/storyboard_no-voice.md`.
- Sounds: a click only where a click is seen, keys only while letters appear.

If no crop is free of private things (a page of search results shows names, faces and history everywhere), use `clip --blur`, or leave the recording out and tell the user what a usable one would show.
