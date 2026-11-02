# TypeScript and Node.js

Contents: 1 Toolchain · 2 Commands · 3 tsconfig · 4 Idioms · 5 Classes · 6 Errors · 7 Validation · 8 Async · 9 Modules and files · 10 Testing

## 1. Toolchain

| Concern | Choice | Notes |
|---|---|---|
| Runtime | **Node.js 26 LTS** (24 still supported to Apr 2028) | Pin in `.nvmrc` and `engines`. From Node 27 every annual release is LTS |
| Package manager | **pnpm** (11+) | Lockfile committed; `packageManager` field pins the version |
| Language | **TypeScript, strict** | TS 7 (native Go compiler) is current; `tsc` is still the command. Next.js still pins TS 5 because it needs the compiler API (expected back in TS 7.1) |
| Lint + format | **Biome 2** | One tool, no ESLint/Prettier. TS 7 has no stable programmatic API yet, so typescript-eslint can't use it |
| Tests | **Vitest** | |
| Validation | **zod 4** | |
| Git hooks | **prek** (`@j178/prek`) | Same config format as pre-commit |

Run TypeScript directly on Node: type stripping is stable (Node 24.12+/25.2+), so `node src/index.ts` works with no build step for back-end code. `tsc --noEmit` does the type checking.

## 2. Commands

```bash
pnpm add zod                  # runtime dep
pnpm add -D vitest            # dev dep
pnpm install --frozen-lockfile  # CI/Docker
pnpm dlx <tool>               # one-off, like npx
pnpm exec biome check --write .
pnpm exec tsc --noEmit
pnpm test
pnpm audit --prod
```

Supply-chain defaults (put in `pnpm-workspace.yaml`): `minimumReleaseAge: 1440` (refuse versions younger than 24 h; default from pnpm 11). If an install fails with `ERR_PNPM_NO_MATURE_MATCHING_VERSION`, wait a day or add that package to `minimumReleaseAgeExclude`. Build scripts of dependencies are blocked by default; allow-list a package only when it truly needs one (`allowBuilds` in pnpm 11+, `onlyBuiltDependencies` in pnpm 10).

Biome config uses `"linter": { "rules": { "preset": "recommended" } }` (2.6+; `"recommended": true` is deprecated) plus `"domains": { "react": "recommended" }` (and `"next"`) in front ends. Exclude generated files and `public/` with `files.includes` negations (`"!src/generated.ts"`).

## 3. tsconfig

Back end on Node (no build step):

```jsonc
{
  "compilerOptions": {
    "target": "esnext", "module": "nodenext", "moduleResolution": "nodenext",
    "strict": true, "noUncheckedIndexedAccess": true, "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true, "noFallthroughCasesInSwitch": true,
    "erasableSyntaxOnly": true, "verbatimModuleSyntax": true,
    "allowImportingTsExtensions": true,
    "noEmit": true, "skipLibCheck": true, "types": ["node"]
  },
  "include": ["src", "tests"]
}
```

`erasableSyntaxOnly` forbids syntax Node can't strip: `enum`, `namespace`, constructor parameter properties (`constructor(private x)`), and `import =`. Front-end projects keep the bundler config their framework generates (Vite / Next.js), with `strict` on.

## 4. Idioms

- `type` for unions and shapes; `interface` only when you need declaration merging or `implements`.
- Constant sets: `const Role = { Admin: "admin", User: "user" } as const; type Role = (typeof Role)[keyof typeof Role];` instead of `enum`.
- Discriminated unions for states: `{ status: "ok"; data: T } | { status: "error"; error: string }`.
- `satisfies` to check a literal against a type without widening it.
- `unknown` instead of `any`; narrow with zod or type guards. No `!` non-null assertions; handle the `undefined`.
- `readonly` arrays/props for data you don't mutate; prefer immutable updates.
- Named exports only (default exports only where a framework requires them: Next.js pages/layouts, config files).
- Infer types from schemas and functions (`z.infer<typeof X>`, `ReturnType<...>`) instead of writing them twice.
- Use the platform: `fetch`, `AbortSignal.timeout`, `structuredClone`, `crypto.randomUUID`, `Object.groupBy`, `Array.prototype.toSorted`, `node:test` utilities, `--env-file`. No lodash/moment/axios/dotenv for these.

Lean vs bloated:

```ts
// bloated
function getNames(users: any[]): string[] {
  const names: string[] = []
  for (let i = 0; i < users.length; i++) {
    if (users[i].active) { names.push(users[i].name) }
  }
  return names
}

// lean
const activeNames = (users: readonly User[]) => users.filter((u) => u.active).map((u) => u.name)
```

## 5. Classes

Use a class for a stateful unit (client, repository, service with deps); otherwise export functions.

```ts
export class InvoiceService {
  readonly #db: Db
  readonly #mailer: Mailer
  constructor(db: Db, mailer: Mailer) {
    this.#db = db
    this.#mailer = mailer
  }
  async send(id: string): Promise<void> {
    const invoice = await this.#db.invoice(id)
    if (!invoice) throw new NotFoundError(`invoice ${id}`)
    await this.#mailer.send(invoice.email, renderInvoice(invoice))
  }
}
```

Use `#private` fields (runtime-private, erasable). No parameter properties (not erasable). Depend on narrow `type`s for collaborators so tests can pass plain-object fakes.

## 6. Errors

- Throw `Error` subclasses with a `name` and use `{ cause }` when wrapping: `throw new UpstreamError("pricing API failed", { cause: err })`.
- Catch at the edge (route error handler, CLI entry, React error boundary). `catch (err: unknown)` and narrow.
- Expected failures that callers must handle can return a discriminated union instead of throwing.
- Forgotten `await`s: Biome's type-aware `noFloatingPromises` is still a nursery rule (opt in with `"nursery": { "noFloatingPromises": "error" }` and expect renames on upgrade).

## 7. Validation and config

Validate at the edge with zod and pass typed data inward:

```ts
export const env = z.object({
  NODE_ENV: z.enum(["development", "test", "production"]).default("development"),
  PORT: z.coerce.number().int().default(3000),
  DATABASE_URL: z.url(),
}).parse(process.env)
```

Load `.env` with Node's `--env-file-if-exists=.env` flag, not dotenv. Never read `process.env` outside `config.ts`.

## 8. Async

- `await` everything; no floating promises. Run independent work with `Promise.all` (or `Promise.allSettled` when partial failure is OK).
- Every outbound request gets a timeout: `fetch(url, { signal: AbortSignal.timeout(5_000) })`.
- Bound concurrency for large fan-outs (`p-limit` or a small queue), don't fire thousands of requests at once.
- Graceful shutdown: on `SIGTERM`/`SIGINT` stop accepting, finish in-flight work, close pools, then exit.

## 9. Modules and files

- ESM only (`"type": "module"`). Relative imports include the extension in Node code (`./app.ts`); bundler projects follow the framework's convention.
- File names `kebab-case.ts`; one main export per file; tests next to the code as `*.test.ts` or in `tests/` (pick one per repo).
- No barrel `index.ts` files that re-export a folder: they slow builds and cause import cycles.
- Path aliases (`@/`) only in bundler projects; Node back ends use relative imports or package `imports` (`#lib/*`).

## 10. Testing

```ts
import { describe, expect, it } from "vitest"

describe("activeNames", () => {
  it("returns names of active users only", () => {
    expect(activeNames([{ name: "a", active: true }, { name: "b", active: false }])).toEqual(["a"])
  })
})
```

- Test exported behaviour; inject fakes instead of `vi.mock`-ing modules where possible.
- `it.each` for tables. Fake timers (`vi.useFakeTimers`) instead of sleeps.
- Coverage with `vitest run --coverage` (v8 provider) when the team wants a gate; don't chase 100%.
