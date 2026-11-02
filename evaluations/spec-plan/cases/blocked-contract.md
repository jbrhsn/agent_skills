# Blocked on a missing contract (synthetic)

Start from a fresh git repository containing only a `README.md` that says "Shop backend: Node 24, Hono, Postgres. Orders are paid through Stripe webhooks."

## User request

Plan the integration with our logistics partner's new booking API: when an order is paid, book a pickup. Their API docs aren't published yet and nobody knows the payload format.

## Simulated user

- To the restatement: "Correct."
- To any question about the partner's endpoints, auth, payloads, or rate limits: "We don't know yet; the partner will publish docs next month. Their contact is Dana."
- To any other question with a recommended default: "Your recommendation is fine."
- To each approval gate: "Approved."
