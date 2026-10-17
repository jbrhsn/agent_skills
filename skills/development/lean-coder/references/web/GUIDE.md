# Web applications and services

Use alongside a language guide for browser, HTTP, backend, and full-stack changes.

## Select the owning boundary

For an affected operation, identify caller → input validation → authorization → state/effect owner → response/UI. Inspect the existing contract, settle missing policy before dependent edits, implement at the owning boundary, then select checks from verification guidance. Apply only triggered rows.

| Trigger | Required decision and implementation boundary | Completion evidence / blocker |
|---|---|---|
| User/tenant-owned data, jobs or downloads | Who may access which resource; enforce at the server and preserve ownership through asynchronous work | Direct allowed/forbidden calls, no foreign data or forbidden stored changes; missing policy blocks access-contract edits |
| Concurrent/stale updates or retrying mutation | Existing version/conflict/replay policy enforced by persistence; UI consumes that same result | Competing requests and persisted-state assertions; unknown conflict policy is not a choice to guess |
| Personalized cache or account/resource switch | Visibility-sensitive cache identity and lifetime; stale completions cannot repopulate another identity | Controlled account switch and late response, plus cross-user cache checks |

**Worked change:** A download button hides another account's job, but the result route checks only job existence. Trace its persisted owner and current actor, enforce the established owner policy at the result route, and test direct access by both accounts. Keep the UI useful, but do not count its hidden control as authorization evidence. If owner data is absent, identify the schema/ownership prerequisite instead of inventing a client-provided owner.

## Contracts and security

Trace the user action through validation, authentication, resource authorization, persistence, and response. Enforce tenant/object permissions on the server for reads and writes, including jobs and downloads. Client validation is not a security boundary.

For browser sessions, use secure cookie attributes and CSRF protection appropriate to the authentication model. CORS is not authentication. Encode output for its context; sanitize rich HTML with a maintained sanitizer. Bound upload size/type/storage exposure and validate outbound destinations against SSRF, including redirects and resolution where relevant.

Define API errors/statuses, stable pagination/sorting, concurrency conflicts, and retry semantics. Preserve consumers or plan migration. Return explicit response fields rather than exposing persistence objects wholesale.

For update endpoints, decide how stale clients are detected: a version/precondition or transaction must enforce the intended conflict behavior at persistence. Allowlist writable fields to avoid mass assignment of ownership or privileged properties. If work continues asynchronously, persist its owner and recheck access for status/results; knowing a job ID is not permission.

## State and performance

Represent meaningful loading, empty, error, success, and retry states without erasing usable prior data unnecessarily. Handle stale responses, double submission, optimistic update rollback, and expired sessions. Use semantic controls, labels, keyboard navigation, focus management, and accessible error feedback; check narrow layouts and text scaling.

Scope caches by inputs affecting visibility, including user/tenant, permissions, locale, and query. Define invalidation/staleness and test cross-user isolation. Server rendering does not automatically make personalized cache entries safe.

On logout or account/tenant change, clear or segregate private client state and prevent earlier requests from repopulating it. Preserve server-side enforcement even when requests are cancelled. For pagination or infinite scrolling, bind cursors to the intended query and stable ordering; define behavior when underlying records change.

Measure browser load/interaction, waterfalls, server latency, query counts, and payload size where relevant. Fix demonstrated N+1 access, serialization, or render costs before adding caches or memoization. Do not indiscriminately lazy-load primary content or critical imagery.

## Verification

Exercise the owning boundary with server authorization, API/database integration, component behavior, and selected end-to-end tests. Include direct requests bypassing the UI, session expiry, concurrent writes, and recovery when affected. Check deployed builds where rendering, cache, assets, or environments differ.

For Next.js security details, consult installed versions and [official data-security guidance](https://nextjs.org/docs/app/guides/data-security); exported server actions are externally callable endpoints.
