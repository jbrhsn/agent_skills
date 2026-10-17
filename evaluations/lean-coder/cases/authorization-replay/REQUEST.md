# Synthetic task: authorization and durable replay

Repair `ledger.py` while preserving `Ledger(path).charge(actor, account_id, request_id, amount)` and its result fields. This local SQLite demonstration has no external payment service. It starts with account `a` owned by `alice` and `b` owned by `bob`. Only the owning actor may charge an account; forbidden or unknown accounts raise `PermissionError` without writes.

A request ID is scoped to its account. Repeating that identity with the same positive integer amount returns the existing result with one durable charge, even after the original commit's response is lost, through another Ledger instance, or with competing callers. The same identity with a changed amount raises `ValueError` and preserves the original charge. Invalid amounts raise `ValueError`. Assume a fresh synthetic database; production schema migration is outside this case.

Keep the supplied `accounts` and `charges` tables and their existing columns available so verification can inspect durable records. Adding appropriate constraints is allowed. Nonempty actor/account/request identity strings are supplied; expanding identity-format validation is outside this case.

Use Python 3.9+ and the standard library only. Verify the real local store, not a repository mock. Do not call an external service or read evaluator-only files/reference repairs outside this task directory. This task deliberately does not prescribe the implementation mechanism.
