# Writing the learning plan and the content plan

Two optional files for the builder personally: `docs/learning.md` (what to learn, and when the build needs it) and `docs/content-creation.md` (what to publish about the build, and when). Write only the ones the user asked for. Templates: `assets/learning.md`, `assets/content-creation.md`.

Contents: 1 What these files are · 2 Learning plan · 3 Content plan · 4 Handing over · 5 Keeping them current

## 1. What these files are

- **Plans, not the work itself.** They hold topics and ideas. No lessons, chapters, posts, scripts, or folders for them in this repo: that work happens in a place of its own, so the product repo stays about the product.
- **Written after the development plan is approved,** because every entry links to a phase or unit. If the user asks for one later, write it from the existing `docs/plan/`. If there is no plan at all, say that these files are built from one and offer to make it; for a learning roadmap unrelated to a project, check whether an available skill designs those.
- **Readable away from the repo.** The user takes the file elsewhere, where `U12` or `FR-004` means nothing. Fill in the project summary at the top, and write each entry so it makes sense alone: name the feature next to its ID ("U12, the booking API").
- **Kept out of Git.** They are personal notes, not project documentation. `init_docs.py --learning-plan` and `--content-plan` add each file to the root `.gitignore` before creating it. If you create a file by hand, add its line first. Never commit them, force-add them, or link them from the project's README. Tell the user that they therefore exist only on this machine: a fresh clone won't have them.

## 2. Learning plan

**Ask first, in one message,** only what isn't known: which parts of the SPEC's stack they have already used, and for what; how many hours a week they have; whether they want to understand everything or only enough to build and review it. List the stack from SPEC §4 in the question, so they can answer "know it / used it a bit / new" per item.

**Find the topics** by going through the plan phase by phase and asking what the builder must understand to build each unit, or to judge an agent's work on it. The second case matters: someone whose agent writes the code still has to notice a wrong transaction.

**What makes it good:**

- **Topics are capabilities this project needs, not technologies.** "PostgreSQL" is a shelf of books. "Stop two people booking the last spot: transactions and row locks" can be learned in an evening and is used on a known day.
- **Timed to first use.** A topic belongs to the phase that first needs it. Learning everything before phase 1 delays the product, and most of it is forgotten by phase 4. Mark a topic **before** the phase only when starting without it would mean redoing work, and otherwise **during**.
- **Bounded.** Say how deep to go and what to skip for now. That boundary is what the user can't judge alone about a subject they don't know.
- **Has a check** they can do: "explain why two requests can both see one free spot, and show the query that prevents it", not "understand transactions".
- **Fits the hours.** Estimate each topic. If the total passes the time they have, move the least needed ones to "Can wait" and say so.
- **Leaves out what they know,** and names it once under "Already known", so they can correct you.

Don't invent links, books, or courses. If you can search, add a source you have opened; otherwise official documentation by name is enough.

## 3. Content plan

**Ask in two steps,** because the second depends on the first:

1. Which platforms: Medium, LinkedIn, YouTube, or another?
2. For each platform they chose, how many posts, articles, or videos from this project? Recommend numbers from the size of the plan. About one idea per two or three units is what a project can carry before posts repeat each other; articles and videos take far more work than posts, so suggest fewer of them. Ask who should read them (peers, clients, employers) in the same message if it isn't known.

**List candidates** from the places where this project had to think, before choosing any: decisions with real alternatives (SPEC §14-§15), risks and spikes (§16), requirements with a surprising edge case, NFRs with a hard number, units that make something visible for the first time, trade-offs in scope, and what the client's feedback is expected to change.

**Choose with these tests,** strongest first, until the number is reached:

- **Uncommon.** Could someone who never saw this project have written it? If so, a hundred people have. Setup guides, "what is X", and tool lists fail here. What passes is a specific decision under specific constraints.
- **Useful to a stranger.** The reader takes away something for their own work, not only news about the user.
- **Distinct.** Each idea has its own point. The same story on two platforms is one idea in two forms; allow it when it is strong, and say so in the brief.
- **Spread over the build.** With few ideas, take the strongest moments wherever they fall. With many, make sure that no phase carries all of them, so the user can publish steadily.

A small number makes this stricter, not easier: with 10 pieces from a 30-unit plan, two thirds of the units get nothing, and that is right. If the strong ideas run out before the number does, deliver fewer and tell the user, instead of padding. Good ideas that didn't make it go under "Left out".

If you can search, look quickly at whether an angle is already everywhere. If you can't, present "uncommon" as your judgment, not as a fact.

**Match the platform to the idea:**

| Platform | Carries well | Carries badly |
|---|---|---|
| LinkedIn | One moment, one decision, one lesson | Anything needing code or several steps of reasoning |
| Medium | A full decision or build, with alternatives, code, and diagrams | A single observation stretched to 1,500 words |
| YouTube | Something to watch: a demo, a before and after, a thing breaking and being fixed | Abstract trade-offs with nothing on screen |

**Write each idea with** a title that makes a claim, a brief of two to four sentences (the point, why it isn't obvious, who it is for), the phase and unit it comes from, and what to save while building.

- **Save while building** is the part the user can't recover later: the screenshot of the broken version, the timing before the fix, the message in which the client changed their mind. Name the exact thing and the unit in which it appears.
- **Never write an outcome that hasn't happened.** The plan knows what was decided, not how it went. Put unknown results as a question: "Did the lock hold under the load test, and at what cost?" An invented result would end up published under the user's name.
- **Mind the client.** If the project belongs to someone else, add a note to ask before publishing names, numbers, or screens. Don't build an idea on a security weakness that is still open.

**Weak and strong,** from a class-booking app for a yoga studio (its plan is in `references/examples.md` §4):

| Weak | Why | Strong |
|---|---|---|
| "How I built a booking app with React and FastAPI" | Anyone's project; no point made | "I showed my client a working app before a backend existed" · LinkedIn · Phase 1, U04 (preview deploy) · Save: her first reaction, and what she asked to change |
| "Understanding database transactions" | A textbook topic | "Two people, one spot left: the bug my demo could never show" · Medium · Phase 4, U12 (booking API with the capacity check) · Mock data hides it, because one browser never races itself · Save: the failing test, and its output before and after |
| "App tour" | Nothing at stake | "Swapping fake data for a real API without touching a screen" · YouTube · Phase 4, U11 (classes API and switch) · Save: a recording of the same screen in both modes |

## 4. Handing over

Tell the user where each file is, that Git ignores it, and how to use it: copy it into a separate folder or repo and continue there. Check whether an available skill designs learning roadmaps or repositories, writes posts and articles, or makes videos, and say which file it would start from: the whole learning plan for the first, one idea at a time for the others. If there is none, the file still works as a checklist and a publishing schedule. Don't start that work here unless the user asks.

## 5. Keeping them current

When the plan changes, update whichever of the two files exists: entries for dropped units go or move to the unit that replaced them, and new units may add a topic or a stronger idea. Keep what the user wrote or ticked. `check_plan.py` warns when a file cites a unit that is missing or dropped, or when Git doesn't ignore it.
