# Writing the UI/UX doc and the mockups

`docs/uiux.md` says what the user sees and does: screens, flows, layout, and visual style. `docs/wireframes.html` shows it, styled, in one file the builder can open in a browser and walk a client through. Templates: `assets/uiux.md`, `assets/wireframes.html`.

Contents: 1 When it applies · 2 Order and approval · 3 Getting the visual style · 4 Writing uiux.md · 5 Building wireframes.html · 6 Size scaling · 7 Changing it later

## 1. When it applies

Write both files whenever the product has a user interface: web, mobile, desktop, or a dApp front end. Skip them for an API, CLI, library, data pipeline, or contracts-only project, and say so in one line. Skip them too when a change only adds a control to an existing screen (a button, a column, a filter): describe it in the unit's Steps instead, because a document for one button costs more than it settles. A change that adds or reworks screens gets a short uiux.md covering only those screens, and mockups of only those screens.

## 2. Order and approval

PRD → uiux.md and wireframes.html → SPEC → plan.

- After the PRD, because screens exist to serve requirements: every screen names the FRs it serves, and a Must FR with a user-facing behaviour shows up on some screen.
- Before the SPEC, because the frontend structure, component library, and client data interface follow from the screens, not the other way round.
- uiux.md and the mockups are approved together, in one summary. The mockups are what the user actually reacts to, so ask them to open the file before approving.
- The mockups are what the builder shows the client. Treat their feedback like any requirement change: it lands in the PRD or uiux.md first, then in the mockups.

## 3. Getting the visual style

The style comes from the user. Ask in the clarify rounds (`clarify.md`, "Look and feel"): brand colours or logo, fonts, two or three apps or sites they like the feel of, mood words, light or dark, density. Record their words in uiux.md §7 **Direction**, and translate them into tokens.

- If they have a brand guide or name a reference site, derive the tokens from it and say which ones you derived.
- If they have no preference, propose two or three short directions (for example "calm and airy: off-white, one deep green accent, generous spacing" or "dense and pro: neutral greys, compact tables, blue accent"), recommend one that fits the users and the context in uiux.md §2, and record the choice with **Source:** agent proposal approved by the user.
- Never present a default template look as the user's style. A client who sees generic indigo buttons reads it as "not my product".
- Check every text and background pair against WCAG AA contrast (4.5:1 for body text) before using it. A brand colour that fails becomes an accent, not a text colour.

## 4. Writing uiux.md

| § | Section | Write |
|---|---|---|
| 1 | Experience goals | 3-5 principles that settle design arguments, each tied to a user goal ("a returning member books in two taps") |
| 2 | Users, devices, context | Main device per role and where they use it; this decides mobile-first or desktop-first |
| 3 | Information architecture | A navigation map (mermaid) and the navigation pattern |
| 4 | Screen inventory | One row per screen: ID, purpose, roles, FRs served |
| 5 | Interaction flows | Each PRD §9 flow walked screen by screen, with its failure branches |
| 6 | Screens | Per screen: layout regions, real content, states, interactions, small-screen changes |
| 7 | Visual style | Direction, source, theme, density, the token table, layout system |
| 8 | Components | Each reusable component with its variants and states |
| 9 | Accessibility | WCAG 2.2 AA defaults, plus anything specific to these users |
| 10 | Content and microcopy | Voice, error wording, empty states |
| 11 | Mock data | Realistic sample records and edge cases, shared by the mockups and the UI-first phases |
| 12 | Changelog | One line per approved change |

**Screen format (parsed by `check_plan.py`).** Each screen in §6 is a heading `### SCR-01 · Name`. IDs follow the rules for every other ID: two digits (three past 99), never renumbered or reused; a removed screen keeps its heading with "Removed in v0.3" under it. Units cite screens on their `Covers` line (`- **Covers:** FR-002, SCR-03`).

What separates a good uiux.md from a filler one:

- **One primary action per screen, named.** If you can't name it, the screen is doing two jobs; split it.
- **Every state is designed.** Empty, loading, error, and success, plus "no permission" where roles differ. Unplanned states get invented during coding, usually badly.
- **Real content.** Labels, headings, and sample values from the user's domain. "Lorem ipsum" hides layout problems (long names, big numbers) and makes clients disengage.
- **Flows include the unhappy path.** A payment that fails, a slot taken while booking, a session that expired.
- **Style is tokens, not adjectives.** "Modern and clean" is not buildable; `--radius: 12px` is.

Quality bar before approval:

- [ ] Every screen serves at least one FR, and every Must FR with user-facing behaviour appears on a screen.
- [ ] Every screen in §6 lists its states and its primary action.
- [ ] §7 records the user's direction in their words and its source, and the text colours pass AA.
- [ ] §11 holds realistic sample data, including at least one empty case and one error case.
- [ ] No framework or library choices (those belong in the SPEC).

## 5. Building wireframes.html

Despite the name, these are styled mockups, not grey boxes: the client should recognise their product. Build them from the template, which already handles the presentation (screen index, click-through, desktop and mobile frames, state switcher, presenter notes). Your work is the screens.

**Firm, because the file has to open anywhere and the checker reads it:**

- One self-contained file. No build step, and no scripts, stylesheets, or images from the network: inline CSS, inline SVG for icons and illustrations, CSS shapes or gradients for photos. A web font link (Google Fonts) is allowed only with a system fallback stack, because the file must still look right offline.
- One `<section class="screen" id="SCR-01" data-title="Name">` per uiux.md §6 heading, with the same IDs.

**Defaults, with their reasons:**

- **Style only through the tokens** in `:root`, copied from uiux.md §7. Then a restyle after client feedback is a change to a few variables, not a rewrite.
- **Wire the flows.** Every primary action links to the screen it leads to (`href="#SCR-03"`), so the builder can demo the main flow by clicking, not by narrating.
- **Show the states.** Give each screen its empty, loading, and error states with `data-state`; clients often care most about what an empty dashboard looks like.
- **Use the §11 mock data,** the same records the UI-first phases will load, so the mockups and the first build tell the same story.
- **Responsive through container queries** (`@container app (max-width: 640px)`), because the device toggle resizes the frame, not the browser window. Check every screen in both frames.
- **Presenter notes** (`<ol class="wf-notes">`, `<span class="wf-pin">`) for what the builder should point out. They toggle off for a clean screenshot.
- Keep the banner saying the content is sample data. It sets expectations without apologising for the work.

Mediocre moves to avoid: a single long page of screenshots instead of separate screens; dead buttons; a style that ignores what the user said; desktop-only layouts for a phone-first audience; external CDNs "just for icons".

## 6. Size scaling

| Tier | uiux.md | wireframes.html |
|---|---|---|
| Small (a change to an existing UI) | §4, §6, §11 for the affected screens; reuse the existing style and say so | Only the new or changed screens, styled like the existing product |
| Medium (new product MVP) | All sections, brief | Every MVP screen with its states |
| Large | All sections; split §6 by area if it passes ~20 screens | One file per area (`wireframes-<area>.html`) if one file grows unwieldy; the checker reads only `wireframes.html`, so keep the main flow there |

## 7. Changing it later

Screen or flow changes follow the same top-down path as requirements (`execute-and-change.md`): PRD if behaviour changes, then uiux.md with a Changelog line, then the mockups, then the units. Update the mockups whenever uiux.md changes screens, so the file the client last saw never contradicts the plan.
