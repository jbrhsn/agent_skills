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
