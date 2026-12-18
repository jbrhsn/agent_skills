# Principles (all languages)

Defaults with their reasons. Break one when the code is clearer for it; an existing codebase's conventions win.

Contents: 1 Minimal code · 2 Structure that scales · 3 Classes vs functions · 4 Naming · 5 Types and validation · 6 Errors · 7 Config and secrets · 8 Logging · 9 Testing · 10 Dependencies · 11 Comments · 12 Performance · 13 Security baseline · 14 Bloat catalog

## 1. Minimal code

- Solve the stated problem only. No "might need later" parameters, flags, hooks, base classes or plugin systems.
- Rule of three: tolerate one duplicate, extract on the third copy (or on the second when the copies must change together). Three similar lines beat one premature helper: until then you are guessing what varies, and a wrong abstraction is harder to undo than duplication.
- Delete dead code, commented-out code, unused imports, unused parameters. Git remembers.
- No pass-through wrappers (a function or class that only forwards to another): they add a hop to every read and protect against nothing.
- No getters/setters around plain data. Use data classes / plain objects.
- Guard clauses and early returns over nested `if`/`else`. Max nesting depth 2-3.
- Use the language's built-ins (comprehensions, `map`/`filter`, `Object.groupBy`, `itertools`, Rust iterators, OpenZeppelin) before writing your own.
- Size budgets (signals, not laws): function ≤ 30 lines, ≤ 4 parameters (else pass an object), file ≤ 300 lines, cyclomatic complexity ≤ 10. The linter config enforces most of these.
- Fewer lines is never worth less clarity. Don't golf: no nested ternaries, no clever one-liners that need a comment.
- Keep the diff on task. In existing code, don't reformat, rename, reorder imports, or add types and docstrings to lines the task doesn't touch: unrelated changes hide the real one from reviewers and cause merge conflicts. Propose cleanups separately.

## 2. Structure that scales

Scale comes from **boundaries**, not from layers you don't need yet. Everything below applies once a codebase has several features; a script or a one-feature app stays flat (see "Size the structure to the task" in `SKILL.md`).

- **Feature-first folders.** Group by what the code does (`users/`, `billing/`, `chat/`), not by technical type (`controllers/`, `models/`). A feature folder holds its routes, logic and schemas. Start with one file per feature; split into `routes`, `service`, `schemas` only when it grows.
- **Three kinds of code**, dependencies pointing inward:
  1. *Edges*: HTTP routes, CLI, UI, contract entry points. Parse input, call logic, format output. No business rules.
  2. *Logic*: plain functions and services. No framework imports where avoidable.
  3. *Adapters*: database, LLM, HTTP, chain clients. One class per external system.
- **One composition root.** `main` / `app` factory builds clients once and passes them in. No hidden globals, no import-time side effects, no singletons reached for from deep inside, because those make tests order-dependent and hide what a function really needs.
- **Shared code** lives in `lib/` (or `core/`) only once two features use it. No `utils.py` junk drawer: name modules by what they do (`slug.py`, `money.ts`).
- **No barrel/index re-export files** unless a framework requires them; import from the defining module. Barrels hide where code lives and invite import cycles.

## 3. Classes vs functions

| Use a class when | Use a function when |
|---|---|
| It holds a client, connection, cache or config across calls | Output depends only on input |
| Several operations share that state | It is a transformation, validation or calculation |
| You need to swap it in tests (fake implementation) | It is called from one place |

In Rust the class is a struct with an `impl` block, and the interface for a fake is a trait (`rust.md` §7). Class rules: dependencies passed through the constructor; no work in the constructor beyond storing them; public methods are the interface; keep private helpers private (`_name` / `#name`); no inheritance for code reuse (compose instead; inherit only to implement an interface/protocol or a framework base). React components, hooks and Next.js server actions are always functions.

## 4. Naming

- Names say what, not how: `unpaid_invoices`, not `filtered_list`. Booleans read as questions: `is_active`, `has_access`.
- Functions are verbs (`send_invoice`), classes are nouns (`InvoiceSender` only if it holds state; otherwise a function).
- No abbreviations except universal ones (`id`, `url`, `db`). No type in the name (`user_dict`).
- Follow the language's case convention; files match their main export.

## 5. Types and validation

- Annotate every public function signature. Let inference handle locals.
- No `Any` / `any`. Use `unknown` / `object` and narrow.
- Model data with types that make invalid states unrepresentable: enums/literal unions over strings, discriminated unions over optional-field soup.
- Validate untrusted input **once** at the edge with a schema (pydantic, zod, serde into newtypes), then pass the typed result inward. Don't re-validate inside: duplicated checks drift apart and blur which layer owns the rule.

## 6. Errors

- Raise/throw specific error types at the point of failure; handle them at the edge, where you can turn them into a response, exit code or retry.
- Never catch to log and continue unless continuing is correct. Never catch-all without re-raising.
- Add context when re-raising (`raise X from e`, `new Error(msg, { cause })`, anyhow's `.context(...)` or a `#[source]` field in Rust).
- Expected outcomes (not found, invalid input) are part of the API: return a clear result or a 4xx, not a 500.
- External calls have timeouts and bounded retries (with backoff) on idempotent operations only.

## 7. Config and secrets

- All environment-specific values come from environment variables, parsed by one typed settings object at startup. Missing required values crash the process with a clear message.
- Commit `.env.example` (names and safe defaults only). Never commit `.env`.
- Secrets never appear in code, logs, error messages, URLs or client bundles.
- No config file for things that never change: use a constant.

## 8. Logging

- Log at boundaries (request in/out, external call failures, jobs), not inside every function.
- Structured (key-value / JSON) in production, human-readable in development.
- Levels: `error` needs a human, `warning` is unexpected but handled, `info` is a business event, `debug` is off in production.
- Never log secrets, tokens, full prompts with user PII, or whole request bodies.

## 9. Testing

- Test public behaviour through the public interface: endpoints, exported functions, contract methods. Not private helpers.
- Prefer real objects and in-memory fakes over mocks. Mocks test that you called something, not that the code works, and they break on every refactor. Fake only at process boundaries (network, LLM, chain), by passing the fake into the constructor.
- One behaviour per test; name tests as sentences (`test_rejects_expired_token`).
- How many: one test per behaviour the change adds or alters, plus the edge cases that matter (empty, invalid, boundary). Cover input variations with one parametrized table, not copies. Don't test the framework, the language, getters, or private helpers on their own.
- Pyramid: many unit tests, some integration tests (real DB in a container when one exists), few end-to-end.
- A bug fix starts with a failing test.
- Tests must be deterministic: no real network, fixed seeds and clocks.

## 10. Dependencies

Before adding one, answer: can the standard library or an existing dependency do it in under ~20 lines? Is it maintained (release in the last year), widely used, and small? Pin via the lockfile; commit the lockfile. Prefer one well-chosen library per concern; never two that overlap.

## 11. Comments

- Code says *what*; comments say *why* (a constraint, a trade-off, a link to an issue). Delete comments that restate the code.
- Docstrings / TSDoc / NatSpec on public APIs only, one line unless behaviour is subtle.
- No TODO without an issue link or owner.

## 12. Performance

Correct first, then measure, then optimize the measured hot spot. Defaults that cost nothing: batch I/O, avoid N+1 queries, use async I/O for concurrent network calls, stream large payloads, paginate lists, add indexes for every filter you query by.

## 13. Security baseline

Validate all input; use parameterized queries only; escape output by default (framework templates/JSX); least-privilege credentials; HTTPS everywhere; dependency audit in CI; rate-limit public endpoints; set CORS to explicit origins; never trust the client (front-end checks are UX, not security).

## 14. Bloat catalog

What coding agents add most often, why it hurts, and what to write instead. Use it in the subtraction pass and in reviews. Examples are Python or TypeScript; the patterns are the same in every language.

| Bloat | Why it hurts | Lean replacement |
|---|---|---|
| Checks the types already rule out | Doubles the code, implies the case can happen, and hides real bugs behind "safe" branches | Trust the type; validate once at the edge |
| `try`/`except` that logs and continues, or returns `None`/a default | Turns a crash with a stack trace into silently wrong data | Let it raise; handle it at the edge |
| `try`/`except` that re-raises the same error | Noise | Remove it |
| Silent fallbacks (`.get(k, {})`, `?? []`, defaults for required settings) | The bug shows up far from its cause | Index directly; fail on missing data |
| Narrating comments, docstrings on private helpers, banner comments | Restate the code and go stale | Delete; comment only the why |
| `class Utils` with static methods; Manager/Helper/Handler without state | A class with no state is a namespace with extra syntax | Module-level functions |
| Interface/ABC/trait with one implementation and no test fake | An indirection that protects against nothing | The concrete class |
| Factory that builds one type; builder for a plain struct | Two hops to call a constructor | Call the constructor |
| Wrapper "for future flexibility" around a library call | Hides the real API and its docs | Call the library directly |
| Config option nobody sets; parameter always passed the default | A code path nobody runs or tests | A constant |
| Unrequested features: endpoints, flags, caching, retries, extra validation | More to test, secure and maintain; scope the user didn't choose | A "Not added" line in the report |
| Many layers for a small feature (route → controller → service → repository → DTO → mapper) | Each field change touches six files | Edge plus logic; add an adapter when there is an external system |
| Old code path kept next to the new one; compatibility shims | Two behaviours to keep correct | Replace it; git remembers |
| Re-validating data already validated at the edge | Rules drift apart | Trust the type |
| Custom retry/HTTP/date/crypto code | Subtle bugs already fixed upstream | The SDK's built-in or one library |
| Copy-pasted block three or more times | Fixes land in one copy only | One function |
| Debug prints, leftover logging, commented-out code | Noise in output and in diffs | Delete before verifying |
| A test per getter; assertions on mock calls; copy-pasted test cases | Slow suite that breaks on refactors and misses behaviour | One test per behaviour; a parametrized table; fakes |

**Defensive checks and swallowed errors**

```python
# bloated: 14 lines, and a failed charge returns None to a caller that never checks
def charge(order: Order, gateway: Gateway) -> Receipt | None:
    if order is None:
        logger.error("order is None")
        return None
    if not isinstance(order.total, Decimal):
        order.total = Decimal(str(order.total))
    try:
        return gateway.charge(order.id, order.total)
    except Exception as e:
        logger.error(f"charge failed: {e}")
        return None

# lean: the types guarantee order and total; a failure raises to the edge
def charge(order: Order, gateway: Gateway) -> Receipt:
    return gateway.charge(order.id, order.total)
```

**Speculative options and a one-implementation interface**

```ts
// bloated: an interface, a factory and an options bag for one CSV format nobody asked to vary
interface Exporter { export(rows: Row[], opts?: ExportOptions): string }
type ExportOptions = { delimiter?: string; includeHeader?: boolean; quoteAll?: boolean }
class CsvExporter implements Exporter { /* 40 lines handling every option */ }
export const createExporter = (kind: "csv"): Exporter => new CsvExporter()

// lean: the one behaviour the feature needs, still correct for names containing commas or quotes
const cell = (value: string | number) => `"${String(value).replaceAll('"', '""')}"`
export const toCsv = (rows: readonly Row[]) =>
  ["id,name,total", ...rows.map((r) => [r.id, r.name, r.total].map(cell).join(","))].join("\n")
```

**Narrating comments**

```python
# bloated
# Loop over the users
for user in users:
    # Check if the user is active
    if user.is_active:
        # Send the email
        send(user)

# lean: the code already says what; this comment says why
for user in users:
    if user.is_active:  # inactive accounts bounced; see INC-142
        send(user)
```
