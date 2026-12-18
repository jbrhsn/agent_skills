# Worked examples

Contents: 1 Adding a feature · 2 Fixing a bug · 3 Simplifying on request

Each example follows the workflow in `SKILL.md` and shows what was noticed, what was rejected, and why. They differ on purpose: learn the moves, not the answers.

## 1. Adding a feature (Python, FastAPI)

**Task:** "Let admins download the orders list as CSV."

**1. Pin down.** One endpoint, `GET /orders/export.csv`, admin only, the same columns as the orders table. Proof: a test downloads it and checks the header and one row.

**2. Read before writing.** `features/orders/routes.py` already has `list_orders()` with the admin dependency `AdminDep`; `service.py` has `OrderService.all()`. The standard library has `csv`. Nothing to install.

**3. Plan.** Edit two files: add `to_csv(orders)` to `features/orders/service.py` and one route to `routes.py`. Add one test file case.

**Rejected while planning, and why:**
- An `ExportService` class with an `Exporter` protocol and `CsvExporter`/`JsonExporter`: only CSV was asked for; a class without state is a function, and an interface with one implementation protects against nothing.
- A `format=csv|json|xlsx` query parameter: no caller needs a second value.
- `pandas` for writing CSV: a large dependency for what `csv.writer` does in four lines.
- Streaming the response: the table has a few thousand rows; buffering is fine. Mention it as a follow-up for when it grows.

**4. Write.**

```python
# service.py
def to_csv(orders: Iterable[Order]) -> str:
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "customer", "total", "created_at"])
    writer.writerows((o.id, o.customer, o.total, o.created_at.isoformat()) for o in orders)
    return out.getvalue()

# routes.py
@router.get("/export.csv")
def export_orders(_: AdminDep, orders: OrdersDep) -> Response:
    return Response(to_csv(orders.all()), media_type="text/csv")
```

**5. Subtraction pass.** The first draft had `if not orders: return ""` (the header-only CSV is the correct output for no orders, so it went), a `try/except Exception` around `writer.writerows` that logged and returned an empty file (a failure should reach the error handler, so it went), and a docstring repeating the function name (deleted). Two tests (admin gets the CSV, non-admin gets 403) instead of five.

**6. Report.** `routes.py +4, service.py +8, test_orders.py +18`; verify green. Not added: streaming for large exports; a JSON export if someone asks.

## 2. Fixing a bug (TypeScript, Node)

**Task:** "Invoices due on the 31st show as overdue a day early for customers in UTC-5."

**1. Pin down.** The due check compares a UTC timestamp with a local-date string. Proof: a test with a due date of `2026-01-31` and a clock at `2026-01-31T23:00:00-05:00` expects "not overdue".

**2. Read before writing.** `src/lib/dates.ts` already has `toCustomerDate(instant, timeZone)`, used by the invoice email. `isOverdue` in `src/features/invoices/service.ts` does its own `new Date(...).toISOString().slice(0, 10)`.

**3. Plan.** Change one line in `isOverdue` to use the existing `toCustomerDate`. Add one test.

**Rejected, and why:**
- Adding a date library (`date-fns-tz`, Luxon): the helper that already exists does the conversion with `Intl.DateTimeFormat`.
- Rewriting the other three date comparisons in the file "while I'm here": they aren't part of the bug and they compare UTC to UTC correctly; a broader change hides the fix from the reviewer. Noted in the report instead.
- A `timeZone ?? "UTC"` fallback: every customer record has a required `timeZone`; a missing one is a data bug that should fail loudly.

**4-5. Write, then subtract.** The failing test first, then the one-line fix. The draft also added a `console.log` of both dates and a comment `// fixed timezone bug`; both went (the commit message says what was fixed).

**6. Report.** `service.ts +1 -1, service.test.ts +9`; the new test failed before the fix and passes after; verify green. Not changed: the other date comparisons in `service.ts` (correct as UTC-to-UTC).

## 3. Simplifying on request (Rust)

**Task:** "This notifications module is too complex, clean it up." (`src/notify/`, 9 files, 640 lines.)

**Baseline.** `cargo test` green, 14 tests. `cargo machete` reports `async-recursion` and `derive_builder` unused. `git grep` for each public item in the module finds external callers of only `send_welcome` and `send_reset`.

**Found, in the order of the simplify moves (`review.md` §4):**
1. Dead: a `SmsChannel` behind a `channels` feature flag that no build enables; two unused crates. Deleted.
2. Options every caller sets the same: `NotifyConfig { retries: 3, backoff_ms: 500, html: true }`, built in one place with constants. Replaced by constants next to the one function that uses them, so behaviour is identical; the config struct and its builder (via `derive_builder`) went.
3. One-implementation trait: `trait Channel` implemented only by `EmailChannel`, and the tests use the real `EmailChannel` against a fake mailer. The trait, its `Box<dyn Channel>` registry and the `ChannelFactory` went; `send_welcome` calls the email function directly.
4. Stateless struct: `TemplateRenderer` with no fields and four methods became four functions.

**Kept, and why:** the `Mailer` trait. It has a real fake in the tests, and it is the boundary to an external service.

**Report.** `src/notify/`: 9 files to 3, -512 / +71 lines; public API unchanged (`send_welcome`, `send_reset`); 14 tests still green, plus 2 characterization tests added first for the reset email body. Left alone: the retry logic in `src/jobs/` (outside the module the user pointed at; it has the same pattern, so it is suggested as a follow-up).
