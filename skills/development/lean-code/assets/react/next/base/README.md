# __NAME__

Next.js 16 app (App Router, Turbopack, React Compiler, Tailwind CSS v4, TypeScript).

## Run

```bash
pnpm dev          # http://localhost:3000
pnpm build        # production build (standalone output)
pnpm start
```

## Develop

```bash
pnpm test         # Vitest + Testing Library
pnpm lint         # Biome lint + format check
pnpm format       # Biome fix
pnpm typecheck
```

## Layout

- `src/app/`: routes. Server Components by default; `"use client"` only on interactive leaves.
- `src/features/<feature>/`: components, server actions and queries for one feature
- `src/components/ui/`: shared presentational components
- `src/lib/`: shared server/client utilities (env parsing, clients)
- Server-only env vars have no prefix; browser vars start with `NEXT_PUBLIC_` and must not hold secrets.

## Docker

```bash
docker build -t __NAME__ .
docker run -p 3000:3000 __NAME__
```
