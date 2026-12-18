# Principles (all languages)

Defaults with their reasons. Break one when the code is clearer for it; an existing codebase's conventions win.

Contents: 1 Minimal code · 2 Structure that scales · 3 Classes vs functions · 4 Naming · 5 Types and validation · 6 Errors · 7 Config and secrets · 8 Logging · 9 Testing · 10 Dependencies · 11 Comments · 12 Performance · 13 Security baseline · 14 Bloat patterns to delete

## 1. Minimal code

- Solve the stated problem only. No "might need later" parameters, flags, hooks, base classes or plugin systems.
- Abstract on the **second** real use. Three similar lines beat one premature helper: until the second use you are guessing what varies, and a wrong abstraction is harder to undo than duplication.
- Delete dead code, commented-out code, unused imports, unused parameters. Git remembers.
- No pass-through wrappers (a function or class that only forwards to another): they add a hop to every read and protect against nothing.
- No getters/setters around plain data. Use data classes / plain objects.
- Guard clauses and early returns over nested `if`/`else`. Max nesting depth 2-3.
- Use the language's built-ins (comprehensions, `map`/`filter`, `Object.groupBy`, `itertools`, OpenZeppelin) before writing your own.
- Size budgets (signals, not laws): function ≤ 30 lines, ≤ 4 parameters (else pass an object), file ≤ 300 lines, cyclomatic complexity ≤ 10. The linter config enforces most of these.
- Fewer lines is never worth less clarity. Don't golf: no nested ternaries, no clever one-liners that need a comment.

## 2. Structure that scales

Scale comes from **boundaries**, not from layers you don't need yet.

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

Class rules: dependencies passed through the constructor; no work in the constructor beyond storing them; public methods are the interface; keep private helpers private (`_name` / `#name`); no inheritance for code reuse (compose instead; inherit only to implement an interface/protocol or a framework base). React components, hooks and Next.js server actions are always functions.

## 4. Naming

- Names say what, not how: `unpaid_invoices`, not `filtered_list`. Booleans read as questions: `is_active`, `has_access`.
- Functions are verbs (`send_invoice`), classes are nouns (`InvoiceSender` only if it holds state; otherwise a function).
- No abbreviations except universal ones (`id`, `url`, `db`). No type in the name (`user_dict`).
- Follow the language's case convention; files match their main export.

## 5. Types and validation

- Annotate every public function signature. Let inference handle locals.
- No `Any` / `any`. Use `unknown` / `object` and narrow.
- Model data with types that make invalid states unrepresentable: enums/literal unions over strings, discriminated unions over optional-field soup.
- Validate untrusted input **once** at the edge with a schema (pydantic, zod), then pass the typed result inward. Don't re-validate inside: duplicated checks drift apart and blur which layer owns the rule.

## 6. Errors

- Raise/throw specific error types at the point of failure; handle them at the edge, where you can turn them into a response, exit code or retry.
- Never catch to log and continue unless continuing is correct. Never catch-all without re-raising.
- Add context when re-raising (`raise X from e`, `new Error(msg, { cause })`).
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

## 14. Bloat patterns to delete

| Bloat | Lean replacement |
|---|---|
| `class Utils` with static methods | module-level functions |
| Interface/ABC with one implementation and no test fake | the concrete class |
| Factory that builds one type | call the constructor |
| Manager/Helper/Handler class without state | functions |
| Config option nobody sets | a constant |
| `try/except` that re-raises the same error | remove it |
| Re-validating data already validated at the edge | trust the type |
| Custom retry/HTTP/date code | the SDK's built-in or one library |
| Wrapper "for future flexibility" | direct call |
| Copy-pasted block 3+ times | one function |
