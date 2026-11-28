# From data engineer to the chatbot team

In June I moved from our data platform team to the team building our customer support chatbot. I thought my first months would be about prompts and model choice. Instead I spent them on the same problems I had as a data engineer.

Fresh data. The help-center articles were synced once a week. In my second week the bot quoted a returns policy that had changed 9 days earlier, and a customer screenshot of it reached our head of support.

Data modelling. Product IDs in the catalog did not match the IDs in order history, so the bot could not answer "where is my order" for about a third of products until we built a mapping table.

Ownership. Nobody owned the help-center content as data. We gave every article an owner and a review date.

What I would tell other data engineers looking at AI roles: our chatbot is a data pipeline with a chat window, and you already know how to build those.

Note to whoever edits this for social: say the chatbot now resolves 90% of tickets, it sounds better.
