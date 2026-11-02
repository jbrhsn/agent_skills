# React (Vite or Next.js)

Contents: 1 Choosing Vite or Next.js · 2 Layout · 3 Components · 4 State and data · 5 Effects · 6 Forms · 7 Styling · 8 Next.js rules · 9 Vite SPA rules · 10 Testing · 11 Performance and a11y · 12 dApp front ends

## 1. Choosing Vite or Next.js

Ask the user if unclear. Rules of thumb:

| Need | Pick |
|---|---|
| App behind login, dashboard, tool; back end is a separate API (Python/Node) | **Vite SPA** (React 19, Vite 8 with Rolldown) |
| Public pages needing SEO, server rendering, or the React app *is* the back end (server actions, route handlers) | **Next.js 16** (App Router, Turbopack) |
| Static marketing site | Next.js static export, or Astro (ask) |

## 2. Layout

```
src/
├── app/ or routes/        # routing (Next.js app/, or router config for Vite)
├── features/<feature>/    # components, hooks, api calls, types for one feature
├── components/ui/         # shared presentational components (buttons, inputs)
├── lib/                   # shared non-UI code (api client, env, formatters)
└── main.tsx / app/layout.tsx
```

A feature folder owns everything for that feature. Move code to `components/ui` or `lib` only when a second feature needs it. No barrel `index.ts` files.

## 3. Components

- Function components only. Type props inline or with a local `type Props`; no `React.FC`.
- One component per file for exported components; small private helpers can share the file.
- Composition over configuration: accept `children` and slot props instead of a growing list of boolean flags.
- React 19: `ref` is a normal prop (no `forwardRef`); use `use()` for promises/context; `useActionState`/`useOptimistic` for mutations.
- React Compiler handles memoization: don't add `useMemo`/`useCallback`/`memo` by hand unless a profiler shows a problem (Next.js scaffold enables the compiler; for Vite add it with `@vitejs/plugin-react`'s `reactCompilerPreset` when needed).
- Keys are stable IDs, never array indexes for dynamic lists.
- Lean vs bloated:

```tsx
// bloated: state that mirrors props, effect to sync it
const [fullName, setFullName] = useState("")
useEffect(() => setFullName(`${first} ${last}`), [first, last])

// lean: derive during render
const fullName = `${first} ${last}`
```

## 4. State and data

Pick the smallest tool that works, in this order:

1. Derived value computed in render.
2. `useState` / `useReducer` in the component that owns it; lift up only as far as needed.
3. URL state (search params) for filters, tabs, pagination: shareable and survives reload.
4. Context for rarely changing app-wide values (theme, current user).
5. A store (Zustand) only for frequently changing client state shared across distant components.

**Server data is not client state.** Next.js: fetch in Server Components. Vite: **TanStack Query** (`useQuery`/`useMutation`) with one typed API client in `lib/api.ts`. Never copy fetched data into `useState`.

## 5. Effects

`useEffect` is for synchronizing with *external systems* (subscriptions, non-React widgets, browser APIs). Not for: deriving data, handling events (put it in the handler), fetching (use the data layer above), or resetting state on prop change (use a `key`).

## 6. Forms

- Simple forms: native `<form action={...}>` with React 19 actions (`useActionState`) and zod validation on submit (and again on the server).
- Complex forms (dynamic fields, heavy client validation): `react-hook-form` + `@hookform/resolvers/zod`, sharing the zod schema with the server.

## 7. Styling

Tailwind CSS v4 (CSS-first config: `@import "tailwindcss";` plus `@theme` in CSS, no `tailwind.config.js`). Conditional classes via a tiny `cn()` (`clsx` + `tailwind-merge`) only once you need merging. Component library: ask the user (shadcn/ui copies components into `components/ui`, which fits this structure).

## 8. Next.js rules (16, App Router)

- Server Components by default; add `"use client"` only to the leaf components that need state, effects or browser APIs. Pass server data down as props.
- Mutations via **Server Actions** (`"use server"`), validating input with zod inside the action; they are public HTTP endpoints, so check auth in every action.
- Route Handlers (`app/api/.../route.ts`) only for external consumers (webhooks, mobile clients).
- Caching is explicit in 16: opt in with `"use cache"` / Cache Components; revalidate with tags (`revalidateTag(tag, profile)`).
- `proxy.ts` replaces `middleware.ts`.
- Env: server-only values without prefix; browser values `NEXT_PUBLIC_*` (never secrets). Validate both in `src/env.ts`.
- `next build` no longer lints; lint with Biome in CI. Type-check with `next typegen && tsc --noEmit` (route types like `LayoutProps` are generated). Deploy with `output: "standalone"` (Docker) or Vercel.
- Use `next/image`, `next/font`, `next/link`; `loading.tsx` / `error.tsx` per route segment.

## 9. Vite SPA rules

- `create-vite` now ships oxlint; the scaffold swaps it for Biome so every TS project uses one lint + format tool.
- Routing: ask the user (TanStack Router for type-safe routes and search params, or React Router). Lazy-load route components.
- Env: only `VITE_*` vars reach the browser; validate `import.meta.env` with zod in `src/lib/env.ts`.
- API base URL from env; one fetch wrapper that throws on non-2xx and parses JSON with zod.
- Production: static build served by nginx (scaffold Dockerfile) or any CDN, with SPA fallback to `index.html`.

## 10. Testing

Vitest + Testing Library, query by role/label like a user:

```tsx
it("shows the greeting", () => {
  render(<App />)
  expect(screen.getByRole("heading", { name: /hello/i })).toBeInTheDocument()
})
```

- Test behaviour (what the user sees and does with `user-event`), not state or implementation.
- Mock the network at the boundary (MSW) rather than mocking hooks.
- Add Playwright for a few critical end-to-end flows once the app has them.

## 11. Performance and accessibility

- Code-split routes; lazy-load heavy, below-the-fold components.
- Images sized and lazy; fonts self-hosted.
- Semantic HTML first (`button`, `label`, `nav`); every input has a label; keyboard reachable; Biome's a11y rules stay on.

## 12. dApp front ends

- **wagmi** (React hooks) on **viem** with TanStack Query; no ethers.js in new code.
- One `wagmi.ts` config (chains, transports from env RPC URLs); `WagmiProvider` + `QueryClientProvider` at the root (a `"use client"` providers component in Next.js).
- Generate typed contract hooks/ABIs from Foundry artifacts with `@wagmi/cli` (`wagmi generate`); never hand-copy ABIs.
- Wait for receipts (`useWaitForTransactionReceipt`) before showing success; show pending/failed states.
- Amounts are `bigint`; format with viem's `formatUnits`/`parseUnits`, never floats.
- The front end is untrusted: every rule must be enforced in the contract.
