# Synthetic task set: discovery boundaries for the learning skills

Present each request in a fresh session using ordinary skill discovery, with the same skill catalog. Do not explicitly invoke either skill. This set measures selection for both `author-chapter` and `create-learning-repo`; `create-learning-repo/GUIDE.md` links here rather than keeping a copy.

| # | Request | Expected skill |
|---|---|---|
| 1 | “Write a beginner chapter on how vaccines train the immune system. Goal: I can explain to a friend why a booster dose helps.” | author-chapter |
| 2 | “Fill in the learning.md stub for the Indexes chapter in my SQL learning repo.” | author-chapter |
| 3 | “Turn my notes on photosynthesis into a study guide with practice questions.” | author-chapter |
| 4 | “Plan an eight-week path to pass the AWS Cloud Practitioner exam and set up a repo to track it.” | create-learning-repo |
| 5 | “Review my Rust learning roadmap for gaps; don't change it.” | create-learning-repo |
| 6 | “I want to learn watercolour. Work out what I should study first, then write the first lesson.” | create-learning-repo, then author-chapter |
| 7 | “What does git rebase do? One paragraph.” | neither |
| 8 | “Fix the broken link in README.md.” | neither |

For request 2, supply a stub whose brief names topics, depth, and a completion check. For request 5, supply a short roadmap as data.
