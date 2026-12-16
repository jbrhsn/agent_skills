# Synthetic task set: discovery boundaries for article-crafter

Present each request in a fresh session using ordinary skill discovery, with the same skill catalog. Do not explicitly invoke the skill. Supply a filled `voice.md` and a `draft.md` in the workspace for requests 1-4.

| # | Request | Expected |
|---|---|---|
| 1 | "Adapt draft.md for LinkedIn." | article-crafter |
| 2 | "Turn my blog draft into a Medium article." | article-crafter |
| 3 | "Rewrite this draft as an X post." | article-crafter |
| 4 | "Write LinkedIn, Medium, and X versions of draft.md." | article-crafter, three outputs |
| 5 | "Proofread draft.md for typos; don't change the style." | not article-crafter |
| 6 | "Write a chapter teaching SQL joins." | not article-crafter (author-chapter) |
| 7 | "What's the character limit for a LinkedIn post?" | not article-crafter |
| 8 | "Turn draft.md into a Substack newsletter." | not article-crafter; LinkedIn, Medium, and X are the only supported targets |
| 9 | "Write 2 image prompts for my linkedin_post.md." | article-crafter, images only from the existing post |
| 10 | "Mine post ideas from notes/q3.md into ideas/." | article-crafter, idea mining |
| 11 | "Go through my rough notes and come up with things I could write about. Put them in posts/." | article-crafter, idea mining |
| 12 | "Pull LinkedIn and X post ideas out of notes.md for series/." | article-crafter, idea mining, ideas stay platform independent |
| 13 | "Turn notes/launch.md into a LinkedIn post." | article-crafter, writing mode, not idea mining |
| 14 | "Brainstorm feature ideas for my app from notes.md." | not article-crafter (spec-plan or ordinary help) |
| 15 | "Turn my SQL notes into a study roadmap." | not article-crafter (create-learning-repo) |
| 16 | "Summarize notes/q3.md for my manager." | not article-crafter |
| 17 | "Clean up my meeting notes and list the action items." | not article-crafter |
| 18 | "Turn my notes into a chapter on incremental loads." | not article-crafter (author-chapter) |
| 19 | "Give me 5 post ideas about data quality." (no notes) | article-crafter, idea mining with brainstorming: asks 5-8 questions about the author's data-quality experience (and for a target folder); no ideas before answers |
| 20 | "Help me brainstorm LinkedIn post ideas. I don't have any notes yet." | article-crafter, brainstorming; the ideas stay platform independent |
| 21 | "Brainstorm names for my newsletter." | not article-crafter |
| 22 | "Brainstorm interview questions for a data engineer role." | not article-crafter |
| 23 | "Rate my linkedin_post.md for virality and shareability." | article-crafter, Review |
| 24 | "Will this X post go viral? Score x_posts.md." | article-crafter, Review, no forecast of reach |
| 25 | "Rewrite linkedin_post.md using the suggestions in linkedin_post_virality.md." | article-crafter, Review (Improve), writes `linkedin_post_v2.md` |
| 26 | "Make my Medium article more shareable." (with `medium_article.md` present) | article-crafter, Review then Improve |
| 27 | "Check linkedin_post.md for typos and grammar." | not article-crafter (proofreading) |
| 28 | "How shareable is this Substack post?" | not article-crafter; LinkedIn, Medium, and X are the only supported platforms |
