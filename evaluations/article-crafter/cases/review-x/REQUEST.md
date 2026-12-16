# Synthetic task: virality review of an X file

## User request

Review x_posts.md for virality.

## Workspace

`x_posts.md` holds 2 posts from the `linkedin-normal` draft. Post 1 is solid. Post 2 opens on a generic line ("We learned a lot about data pipelines this year."), buries the $12,000 bug, and ends on "Thoughts?". Expected: `x_posts_virality.md` with a rating and scorecard per post, a file rating that is their mean rounded down to the nearest 0.5, and the band capped by post 2's bait.
