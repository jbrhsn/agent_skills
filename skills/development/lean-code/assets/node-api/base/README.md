# __NAME__

TypeScript HTTP API on Node.js __NODE__ (Hono + zod). Node runs the `.ts` files directly; `tsc` only type-checks.

## Run

```bash
cp .env.example .env
pnpm dev              # watch mode, http://localhost:3000/health
pnpm start            # production start
```

## Develop

```bash
pnpm add <pkg>        # runtime dependency
pnpm add -D <pkg>     # dev dependency
pnpm test             # Vitest
pnpm lint             # Biome lint + format check
pnpm format           # Biome fix
pnpm typecheck        # tsc
```

## Layout

- `src/index.ts`: process entry (serve, graceful shutdown)
- `src/app.ts`: `createApp(deps)` with middleware, routes, error handler; exports `AppType` for `hono/client`
- `src/config.ts`: env schema
- `src/features/<feature>/`: `routes.ts` (HTTP edge), `service.ts` (logic/state), `schema.ts` (zod)
- `src/features/notes` is an example: rename or delete it.

## Docker

```bash
docker build -t __NAME__ .
docker run --env-file .env -p 3000:3000 __NAME__
```
