# __NAME__

React 19 single-page app (Vite, Tailwind CSS v4, TypeScript).

## Run

```bash
pnpm dev          # http://localhost:5173
pnpm build        # type-check + production build into dist/
pnpm preview      # serve the build locally
```

## Develop

```bash
pnpm test         # Vitest + Testing Library
pnpm lint         # Biome lint + format check
pnpm format       # Biome fix
pnpm typecheck
```

## Layout

- `src/features/<feature>/`: components, hooks and API calls for one feature
- `src/components/ui/`: shared presentational components (once two features need them)
- `src/lib/`: shared non-UI code (API client, env parsing)
- Browser env vars must start with `VITE_`; never put secrets in them.

## Docker

```bash
docker build -t __NAME__ .
docker run -p 8080:8080 __NAME__     # nginx serving dist/ with SPA fallback
```
