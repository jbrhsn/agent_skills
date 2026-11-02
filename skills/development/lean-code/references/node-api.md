# Node.js HTTP API (Hono)

Contents: 1 Why Hono · 2 Layout · 3 App factory and DI · 4 Routes and validation · 5 Errors · 6 Production concerns · 7 Data access · 8 Typed client · 9 Testing

## 1. Why Hono

Hono is small, TypeScript-first, built on web standards (`Request`/`Response`), runs on Node, Bun, Deno, Workers and Lambda unchanged, and needs the fewest lines for typed routes with validation. On Node it serves through `@hono/node-server`; measured throughput is on par with Fastify and well ahead of Express 5. Use **Fastify** instead only if the team already relies on its plugin ecosystem; don't start new APIs on Express.

## 2. Layout

```
src/
├── index.ts          # process entry: serve, graceful shutdown
├── app.ts            # createApp(deps): middleware, routes, error handler
├── config.ts         # env schema (zod)
├── features/
│   └── notes/
│       ├── routes.ts   # HTTP edge: validate, call service, respond
│       ├── service.ts  # NoteService class (state/deps) or plain functions
│       └── schema.ts   # zod schemas + inferred types
└── lib/              # shared code used by 2+ features
tests/
```

## 3. App factory and dependency injection

`createApp(deps)` takes every external dependency as an argument; `index.ts` builds the real ones once. Tests build the app with fakes, no module mocking.

```ts
export type Deps = { notes: NoteService }

export const createApp = ({ notes }: Deps) =>
  new Hono()
    .use(logger(), secureHeaders())
    .get("/health", (c) => c.json({ status: "ok" }))
    .route("/notes", noteRoutes(notes))
    .onError(errorHandler)

export type AppType = ReturnType<typeof createApp>
```

Chain the calls (`.get().route()`) so the route types accumulate into `AppType`.

## 4. Routes and validation

```ts
export const noteRoutes = (notes: NoteService) =>
  new Hono()
    .get("/", (c) => c.json(notes.list()))
    .post("/", zValidator("json", NewNote), (c) => c.json(notes.add(c.req.valid("json")), 201))
```

- Validate `json`, `query`, `param` and `header` with `@hono/zod-validator`; invalid input returns 400 automatically.
- Handlers stay 1-5 lines: validate, call the service, return. Business rules live in the service.
- Return explicit status codes; use `c.notFound()` / typed errors for misses.

## 5. Errors

One `onError` handler maps known error classes to status codes and logs the rest:

```ts
export const errorHandler: ErrorHandler = (err, c) => {
  if (err instanceof HTTPException) return err.getResponse()
  if (err instanceof NotFoundError) return c.json({ error: err.message }, 404)
  console.error(err)
  return c.json({ error: "Internal Server Error" }, 500)
}
```

Never leak stack traces or internal messages in 5xx responses.

## 6. Production concerns

- **Health:** `GET /health` (liveness, no dependencies). Add `/ready` that checks DB/queue when you have them.
- **Shutdown:** handle `SIGTERM`/`SIGINT`: `server.close()`, close pools, exit. Orchestrators send SIGTERM before killing.
- **Timeouts and limits:** `hono/timeout` for slow handlers, `hono/body-limit` on upload routes, `AbortSignal.timeout` on outbound calls.
- **Security headers and CORS:** `secureHeaders()`; `cors({ origin: [explicit origins] })`, never `*` with credentials.
- **Rate limiting:** at the gateway/proxy if you have one; otherwise a middleware backed by Redis (in-memory limits break with replicas).
- **Logging:** Hono's `logger()` for development; for production JSON logs use `pino` (one logger instance, created in `index.ts`, passed in deps).
- **Auth:** ask the user (session cookies vs JWT vs provider like Clerk/Auth.js/WorkOS). Use `hono/jwt` or the provider's middleware; never hand-roll crypto.

## 7. Data access

Ask the user which database before adding one. Defaults when they have no preference: PostgreSQL with **Drizzle ORM** (TypeScript schema, SQL-like queries, generated migrations via `drizzle-kit`). Put queries in a repository class per aggregate (`NoteRepo`) injected into the service; services never import the DB client directly. Run migrations as a separate deploy step, not on app boot.

## 8. Typed client (RPC)

When the consumer is TypeScript (your React app), export `AppType` and use `hc<AppType>(baseUrl)` from `hono/client` for end-to-end types without codegen. Keep the API package's types importable (monorepo workspace or a shared types package).

## 9. Testing

Test through HTTP with `app.request()`; no server, no port:

```ts
const app = createApp({ notes: new NoteService() })

it("creates a note", async () => {
  const res = await app.request("/notes", { method: "POST", body: JSON.stringify({ text: "hi" }), headers: { "content-type": "application/json" } })
  expect(res.status).toBe(201)
})
```
