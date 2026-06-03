# CLAUDE.md

> **Behavioral guidelines** (Think Before Coding / Simplicity First / Surgical Changes) live in `~/.claude/CLAUDE.md`. This file holds only project-specific instructions.

## Never commit

Never run `git commit`, `git push`, or any other git command that creates or publishes commits in this repo. The user handles all commits and pushes themselves. This applies even when work appears "done", tests pass, or `make quality` is green — leave changes staged or unstaged for the user to review and commit. The only exception is when the user explicitly says "commit this" or "push this" in the current turn.

## Team Agents

For larger tasks, use specialized agent teammates. Definitions live in `.claude/agents/`.

| Agent | Purpose |
|---|---|
| `frontend-ui` | Next.js pages, components, layout, charts, Shadcn/ui, TailwindCSS, next-intl |
| `frontend-state` | Zustand stores, TanStack Query hooks, react-hook-form + Zod schemas, apiFetch |
| `contracts` | OpenAPI spec (`contracts/spec.yaml`) + Orval codegen |
| `backend` | Django endpoints, serializers, models |
| `devops` | Docker, compose files, deploy script, Traefik |
| `qa` | Verification — `make quality` + SonarQube triage |

### Workflow

| Task type | Sequence |
|---|---|
| UI-only change | frontend-ui → qa |
| New store / hook | frontend-state → qa |
| New endpoint (full stack) | contracts → backend → frontend-state → frontend-ui → qa |
| Docker / deploy change | devops → qa |

**Always spawn qa last.** No task is complete without QA verification.

## Implementation tracking

`specs/IMPLEMENTATION.md` is the source of truth for implementation progress. **Whenever a task (`Tx.y`) is completed** — its "Done when" condition met and `make quality` green — update that file in the same change:

1. Tick the task's heading checkbox: `### [ ] Tx.y —` → `### [x] Tx.y —`.
2. In the `## Progress` section, bump the affected phase's `Done` count and the **Overall** count, then redraw both bars and the trailing `%`. Each bar is 20 chars wide: `round(done / total × 20)` filled `▓`, the remainder `░`.

## Stack

pnpm · TypeScript 5 (strict) · Next.js 16 + React 19 (App Router only) · TailwindCSS v4 (CSS-first, no tailwind.config.ts) · Shadcn/ui + Radix UI · next-themes · Zustand 5 · TanStack Query v5 · Native fetch (typed wrapper, no Axios) · react-hook-form 7 + Zod v4 · date-fns · Sonner · next-intl · next-auth (Auth.js v5) · react-error-boundary · Recharts (default) / Chart.js (>5k points only) · react-grid-layout · TanStack Table v8 (default) / AG Grid (complex only) · Orval + MSW + openapi-zod-client · ESLint (next/core-web-vitals + @typescript-eslint) · Prettier · Husky + lint-staged · commitlint

## Repo Structure

Monorepo: separate `frontend/` and `backend/` dirs. Never mix code between them.

```
project-root/
├── CLAUDE.md
├── .env                    # GITIGNORED
├── .env.example            # Committed, always in sync
├── Makefile
├── deploy                  # Deploy script (prod/staging/dev)
├── docker-compose.dev.yml
├── docker-compose.prod.yml
├── docker-compose.mock.yml # MSW mock backend for early deploy
├── docker/
│   ├── frontend.Dockerfile
│   ├── backend.Dockerfile
│   └── Dockerfile.mockserver
├── traefik/                # Traefik reverse-proxy route config
├── contracts/
│   └── spec.yaml           # OpenAPI 3.1 — shared source of truth
├── frontend/
│   ├── package.json
│   ├── orval.config.ts
│   └── src/  ...
└── backend/                # Django API (separate team)
```

## Frontend Structure

```
frontend/src/
├── app/
│   ├── [locale]/
│   │   ├── (auth)/
│   │   │   ├── dashboard/
│   │   │   │   ├── page.tsx
│   │   │   │   └── loading.tsx
│   │   │   ├── layout.tsx
│   │   │   └── error.tsx
│   │   ├── (public)/
│   │   │   ├── login/page.tsx
│   │   │   └── layout.tsx
│   │   ├── layout.tsx
│   │   ├── not-found.tsx
│   │   └── global-error.tsx
│   └── api/
├── components/
│   ├── ui/                 # Shadcn — DO NOT EDIT
│   ├── charts/
│   ├── dashboard/
│   ├── forms/
│   ├── layout/
│   ├── shared/
│   ├── providers.tsx
│   └── msw-provider.tsx
├── hooks/
├── stores/                 # Zustand — one file per domain
├── api/
│   ├── generated/          # Orval output — DO NOT EDIT
│   └── msw/
│       ├── browser.ts
│       └── handlers.ts
├── lib/                    # fetch client, utils
├── types/
├── messages/               # next-intl JSON
│   ├── en.json
│   └── fr.json
└── styles/
    └── globals.css
```

## .env.example

```env
NEXT_PUBLIC_API_URL=/api/v1
NEXT_PUBLIC_API_MOCKING=enabled
NEXT_PUBLIC_APP_NAME=
NEXT_PUBLIC_BASE_PATH=
NEXTAUTH_URL=http://localhost:3000
NEXTAUTH_SECRET=
DJANGO_API_URL=
DJANGO_SECRET_KEY=
DATABASE_URL=
COMPOSE_PROJECT_NAME=energy-platform
```

Rules: `.env` gitignored. Browser-exposed vars must be `NEXT_PUBLIC_*`. Never hardcode URLs/secrets.

## Makefile

```makefile
.PHONY: dev start stop build install lint lint-fix format typecheck generate prepare mock-server deploy

dev:            ## Frontend + MSW mocking
	cd frontend && pnpm dev
dev-no-mock:    ## Frontend, real backend
	cd frontend && pnpm dev:no-mock
start:
	docker compose -f docker-compose.prod.yml up -d
stop:
	docker compose -f docker-compose.prod.yml down
build:
	docker compose -f docker-compose.prod.yml build
install:
	cd frontend && pnpm install
lint:
	cd frontend && pnpm lint
lint-fix:
	cd frontend && pnpm lint --fix
format:
	cd frontend && pnpm prettier --write "src/**/*.{ts,tsx,css}"
typecheck:
	cd frontend && pnpm typecheck
generate:       ## Orval codegen from OpenAPI spec
	cd frontend && pnpm generate:api
prepare:        ## Setup Husky hooks after install
	cd frontend && pnpm husky
mock-server:    ## Run standalone mock API server locally
	cd frontend && pnpm mock-server
deploy:         ## Deploy: make deploy ENV=prod [FLAGS="--build"]
	./deploy $(ENV) $(FLAGS)
```

Always use `make` commands. Never raw docker/pnpm in CI.

## package.json Scripts

```json
{
  "dev": "NEXT_PUBLIC_API_MOCKING=enabled next dev",
  "dev:no-mock": "next dev",
  "build": "next build",
  "start": "next start",
  "lint": "next lint",
  "generate:api": "orval",
  "typecheck": "tsc --noEmit",
  "mock-server": "tsx src/api/msw/server.ts"
}
```

## Docker

Multi-stage Dockerfiles. Install via `pnpm install --frozen-lockfile`. Never copy `.env` into images — inject via `env_file` or build args.

### next.config.js

```js
import createNextIntlPlugin from "next-intl/plugin";

const withNextIntl = createNextIntlPlugin("./src/lib/i18n/request.ts");

/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  output: "standalone",
  basePath: process.env.NEXT_PUBLIC_BASE_PATH || "",
  async rewrites() {
    const backendUrl = process.env.DJANGO_API_URL || "http://localhost:8000";
    return [
      {
        source: "/api/:path*",
        destination: `${backendUrl}/api/:path*`,
      },
    ];
  },
};

export default withNextIntl(nextConfig);
```

Key settings:
- `output: "standalone"` — produces a self-contained `server.js` (no `node_modules` in prod image)
- `basePath` — driven by `NEXT_PUBLIC_BASE_PATH` env var (empty for local dev, set at build time for subpath deploy)
- `rewrites` — proxies `/api/*` to `DJANGO_API_URL` so the frontend and backend share the same origin

### Frontend Dockerfile

Multi-stage: `deps` → `builder` → `runner`. Accepts build args that Next.js inlines at build time:

```dockerfile
FROM node:22-alpine AS base
RUN corepack enable && corepack prepare pnpm@latest --activate

FROM base AS deps
WORKDIR /app
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile

FROM base AS builder
WORKDIR /app
COPY --from=deps /app/node_modules ./node_modules
COPY frontend/ .
ENV NEXT_TELEMETRY_DISABLED=1
ARG DJANGO_API_URL=http://backend:8000
ENV DJANGO_API_URL=$DJANGO_API_URL
ARG NEXT_PUBLIC_BASE_PATH=""
ENV NEXT_PUBLIC_BASE_PATH=$NEXT_PUBLIC_BASE_PATH
ARG NEXT_PUBLIC_API_URL=/api
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL
RUN pnpm run build

FROM base AS runner
WORKDIR /app
ENV NODE_ENV=production
RUN addgroup --system --gid 1001 nodejs && adduser --system --uid 1001 nextjs
COPY --from=builder /app/public ./public
RUN mkdir .next && chown nextjs:nodejs .next
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static
USER nextjs
EXPOSE 3000
CMD ["node", "server.js"]
```

`NEXT_PUBLIC_*` and `DJANGO_API_URL` are build args because Next.js inlines them at build time. `sharp` must be a production dependency for `next/image` optimization in standalone mode.

### Mock Server Dockerfile

Single-stage, runs the same MSW handlers as a real HTTP server via `@mswjs/http-middleware`:

```dockerfile
FROM node:22-alpine
RUN corepack enable && corepack prepare pnpm@latest --activate
WORKDIR /app
COPY frontend/package.json frontend/pnpm-lock.yaml ./
RUN pnpm install --frozen-lockfile
COPY frontend/tsconfig.json ./
COPY frontend/src/ ./src/
EXPOSE 8000
CMD ["pnpm", "mock-server"]
```

### docker-compose.dev.yml

```yaml
services:
  frontend:
    build: { context: ., dockerfile: docker/frontend.Dockerfile, target: dev }
    ports: ["3000:3000"]
    volumes: [./frontend:/app, /app/node_modules]
    env_file: .env
```

### docker-compose.prod.yml

Full stack with real backend, database, and cache:

```yaml
services:
  db:
    image: postgres:18
    # ... healthcheck, volumes
  redis:
    image: docker.dragonflydb.io/dragonflydb/dragonfly
    # ... healthcheck
  backend:
    build: { context: ., dockerfile: docker/Dockerfile.backend }
    depends_on: { db: { condition: service_healthy }, redis: { condition: service_healthy } }
    env_file: .env
  frontend:
    build:
      context: .
      dockerfile: docker/Dockerfile.frontend
      args:
        DJANGO_API_URL: http://backend:8000
        NEXT_PUBLIC_BASE_PATH: /your-subpath
        NEXT_PUBLIC_API_URL: /your-subpath/api
    ports: ["3000:3000"]
    depends_on: [backend]
```

### docker-compose.mock.yml

Lightweight stack for early deployment before the real backend exists. No DB/Redis — the MSW mock server responds to API calls:

```yaml
services:
  backend:
    build: { context: ., dockerfile: docker/Dockerfile.mockserver }
    environment:
      PORT: "8000"
    healthcheck:
      test: ["CMD", "wget", "-qO-", "http://localhost:8000/api/health"]
  frontend:
    build:
      context: .
      dockerfile: docker/Dockerfile.frontend
      args:
        DJANGO_API_URL: http://backend:8000
        NEXT_PUBLIC_BASE_PATH: /your-subpath
        NEXT_PUBLIC_API_URL: /your-subpath/api
    ports: ["3000:3000"]
    depends_on:
      backend: { condition: service_healthy }
```

## Subpath Deployment (basePath)

Deploy behind a reverse proxy (e.g. Traefik) at a subpath without prefix stripping — the app handles its own prefix via Next.js `basePath`.

### How it works

1. `NEXT_PUBLIC_BASE_PATH` drives `basePath` in `next.config.js` — empty for local dev, set at Docker build time for production
2. Next.js automatically prefixes all `<Link href>` and router navigation with `basePath`
3. `next/image` `<Image>` does NOT auto-prepend `basePath` — use the `withBasePath()` utility

### `withBasePath()` utility

Located in `src/lib/utils.ts`:

```ts
const basePath = process.env.NEXT_PUBLIC_BASE_PATH || "";

export function withBasePath(path: string): string {
  if (!basePath || path.startsWith(basePath)) return path;
  return `${basePath}${path}`;
}
```

Rules:
- Always use `next/image` `<Image>` (never raw `<img>`) — for optimization and basePath support
- Wrap all `<Image src>` paths with `withBasePath()`: `<Image src={withBasePath("/logo.svg")} ... />`
- For i18n redirects, use `redirect()` from `@/lib/i18n/navigation` (not `next/navigation`) so basePath is respected
- The i18n middleware matcher must include `"/"` explicitly to handle the subpath root

### Traefik route (no stripPrefix)

The reverse proxy routes requests to the app without stripping the prefix. Next.js `basePath` handles the prefix internally:

```yaml
http:
  routers:
    my-app:
      rule: "Host(`example.com`) && PathPrefix(`/my-subpath`)"
      service: my-app
      entryPoints: [websecure]
      tls: { certResolver: letsencrypt }
  services:
    my-app:
      loadBalancer:
        servers:
          - url: "http://app-host:3000"
```

## Deploy Script

`./deploy <prod|staging|dev>` — automated deployment pipeline.

| Environment | Compose file | Backend |
|---|---|---|
| `prod` | `docker-compose.prod.yml` | Real Django + DB + Redis |
| `staging` | `docker-compose.prod.yml` | Real Django + DB + Redis |
| `dev` | `docker-compose.mock.yml` | MSW mock server (no DB/Redis) |

The script: builds images → pushes to a container registry → deploys via SSH → configures Traefik routes.

Options: `--build` (force rebuild, no cache), `--dry-run` (preview only).

Configuration: `deploy.ini` (hosts, registry, paths) + `.env` (secrets via `DEPLOY_*` vars).

## Shadcn Init

Run inside `frontend/`:

```bash
pnpm dlx shadcn@latest create \
  --preset "https://ui.shadcn.com/init?base=radix&style=maia&baseColor=zinc&theme=zinc&iconLibrary=lucide&font=inter&menuAccent=subtle&menuColor=default&radius=default&template=next&rtl=false" \
  --template next
```

## TailwindCSS v4

No `tailwind.config.ts`. Use `@theme` in CSS:

```css
/* frontend/src/styles/globals.css */
@import "tailwindcss";

@theme {
  --font-sans: "Inter", ui-sans-serif, system-ui, sans-serif;
  --color-energy-green: oklch(0.72 0.17 142);
  --color-energy-red: oklch(0.63 0.2 25);
  --breakpoint-dashboard: 1400px;
}
```

Key rules: No `@tailwind` directives — use `@import "tailwindcss"`. No `@apply` — use CSS vars. Container queries built-in via `@container` + `@sm`/`@md`/`@lg`. Use `@custom-variant` for multi-theme.

## Naming

- Files: `kebab-case.tsx` / `.ts`
- Components: `PascalCase` function declarations (not arrow functions)
- Hooks: `use` prefix → `useEnergyReadings.ts`
- Stores: `use` prefix + `Store` suffix → `useDashboardStore.ts`
- Types: `PascalCase`. Prefer `interface` for objects, `type` for unions.
- Zod: `camelCase` + `Schema` suffix → `energyReadingSchema`
- Never edit files in `src/api/generated/`

## Import Order

```tsx
// 1. React / Next.js
import { useState } from "react";
import { useRouter } from "next/navigation";
// 2. External libraries
import { useQuery } from "@tanstack/react-query";
import { z } from "zod";
// 3. Internal @/ aliases
import { Button } from "@/components/ui/button";
import { cn } from "@/lib/utils";
// 4. Relative / types
import type { EnergyChartProps } from "./types";
```

## Next.js File Conventions

| File | Purpose | Type |
|---|---|---|
| `page.tsx` | Route UI | Server |
| `layout.tsx` | Shared layout | Server |
| `loading.tsx` | Suspense fallback (skeleton) | Server |
| `error.tsx` | Error boundary | **Client** |
| `not-found.tsx` | 404 UI | Server |
| `global-error.tsx` | Top-level fallback | **Client** |

Always create `loading.tsx` for data-fetching routes (skeletons, not spinners). Always create `error.tsx` at route group level (`"use client"` required). Create `not-found.tsx` at app root.

## Component Rules

- Function declarations: `export function Foo() {}` — not arrow functions.
- Use `cn()` from `@/lib/utils` for class composition. Never concatenate strings.
- Co-locate types in the same file unless shared.
- Wrap fallible components in `<ErrorBoundary>`.
- All user-facing text via `next-intl` `useTranslations()` / `getTranslations()`. Never hardcode strings.
- Default to Server Components. `"use client"` only when needed (hooks, browser APIs, event handlers, Zustand, TanStack Query).
- Keep client components minimal — push data fetching to server components.
- Always use `next/image` `<Image>`, never `<img>` tags. Wrap `src` with `withBasePath()` from `@/lib/utils` for subpath deployment compatibility.

### Page Pattern

```tsx
// src/app/[locale]/(auth)/dashboard/page.tsx
import { getTranslations } from "next-intl/server";
import { DashboardShell } from "@/components/dashboard/dashboard-shell";

export default async function DashboardPage() {
  const t = await getTranslations("dashboard");
  return <DashboardShell title={t("title")} />;
}
```

```tsx
// src/components/dashboard/dashboard-shell.tsx
"use client";
import { ErrorBoundary } from "react-error-boundary";
import { DashboardGrid } from "@/components/dashboard/dashboard-grid";
import { DashboardErrorFallback } from "@/components/shared/error-fallbacks";

export function DashboardShell({ title }: { title: string }) {
  return (
    <div>
      <h1 className="text-2xl font-semibold">{title}</h1>
      <ErrorBoundary FallbackComponent={DashboardErrorFallback}>
        <DashboardGrid />
      </ErrorBoundary>
    </div>
  );
}
```

## State Management

| Data | Tool |
|---|---|
| Server/API data | TanStack Query |
| UI-only state | Zustand |
| Form state | react-hook-form |
| URL state | Next.js searchParams |
| Theme | next-themes |

### Zustand: one flat store per domain

```ts
// src/stores/use-dashboard-store.ts
import { create } from "zustand";

interface DashboardState {
  isEditingLayout: boolean;
  activePresetId: string | null;
  timeRange: "1h" | "24h" | "7d" | "30d";
  setTimeRange: (range: DashboardState["timeRange"]) => void;
  toggleEditMode: () => void;
  setActivePreset: (id: string | null) => void;
}

export const useDashboardStore = create<DashboardState>((set) => ({
  isEditingLayout: false,
  activePresetId: null,
  timeRange: "24h",
  setTimeRange: (timeRange) => set({ timeRange }),
  toggleEditMode: () => set((s) => ({ isEditingLayout: !s.isEditingLayout })),
  setActivePreset: (activePresetId) => set({ activePresetId }),
}));
```

### TanStack Query: use Orval hooks when available

Manual pattern for early prototyping:

```ts
import { useQuery } from "@tanstack/react-query";
import { apiFetch } from "@/lib/api-client";
import type { EnergyReading } from "@/types/energy";

export function useEnergyReadings(deviceId: string, timeRange: string) {
  return useQuery({
    queryKey: ["energy-readings", deviceId, timeRange],
    queryFn: () =>
      apiFetch<EnergyReading[]>(`/devices/${deviceId}/readings?range=${timeRange}`),
  });
}
```

## API Client

Typed `fetch` wrapper at `src/lib/api-client.ts`. Used by Orval and manual hooks.

```ts
import { toast } from "sonner";

const BASE_URL = process.env.NEXT_PUBLIC_API_URL ?? "/api/v1";

export class ApiError extends Error {
  constructor(public status: number, public statusText: string, public body?: unknown) {
    super(`API Error ${status}: ${statusText}`);
    this.name = "ApiError";
  }
}

export async function apiFetch<T>(path: string, options: RequestInit = {}): Promise<T> {
  const url = `${BASE_URL}${path}`;
  const headers: HeadersInit = {
    "Content-Type": "application/json",
    ...options.headers,
    // JWT: const session = await getSession();
    // ...(session?.accessToken && { Authorization: `Bearer ${session.accessToken}` }),
  };

  const response = await fetch(url, { ...options, headers });

  if (!response.ok) {
    if (response.status === 401) { /* redirect to login or refresh */ }
    if (response.status >= 500) { toast.error("Server error. Please try again later."); }
    const body = await response.json().catch(() => undefined);
    throw new ApiError(response.status, response.statusText, body);
  }

  if (response.status === 204) return undefined as T;
  return response.json() as Promise<T>;
}
```

## Data Contract Workflow

OpenAPI spec at `contracts/spec.yaml` (repo root). Shared between frontend (Orval) and backend (drf-spectacular).

Flow:
1. Edit `contracts/spec.yaml`
2. `make generate` → typed fetch client + TanStack Query hooks + Zod schemas in `src/api/generated/`
3. Write MSW handler in `src/api/msw/handlers.ts`
4. Build UI using generated hooks
5. Handoff: Django team implements against same spec
6. Go live: set `NEXT_PUBLIC_API_URL` to real API, disable MSW

### Orval Config

```ts
// frontend/orval.config.ts
import { defineConfig } from "orval";

export default defineConfig({
  api: {
    input: "../contracts/spec.yaml",
    output: {
      target: "./src/api/generated/endpoints.ts",
      schemas: "./src/api/generated/schemas",
      client: "react-query",
      httpClient: "fetch",
      override: {
        mutator: { path: "./src/lib/api-client.ts", name: "apiFetch" },
        query: { useQuery: true, useMutation: true },
      },
    },
  },
});
```

### MSW Handler Example

```ts
// src/api/msw/handlers.ts
import { http, HttpResponse } from "msw";

export const handlers = [
  http.get("/api/v1/devices/:deviceId/readings", ({ params }) => {
    return HttpResponse.json([
      { timestamp: "2026-02-17T10:00:00Z", value: 42.5, unit: "kWh" },
      { timestamp: "2026-02-17T11:00:00Z", value: 38.2, unit: "kWh" },
    ]);
  }),
];
```

## MSW Setup

MSW active only when `NEXT_PUBLIC_API_MOCKING=enabled`. Uses `onUnhandledRequest: "warn"`.

```tsx
// src/components/msw-provider.tsx
"use client";
import { use, Suspense } from "react";

const mockingEnabledPromise =
  typeof window !== "undefined" && process.env.NEXT_PUBLIC_API_MOCKING === "enabled"
    ? import("@/api/msw/browser").then(({ worker }) => worker.start({ onUnhandledRequest: "warn" }))
    : Promise.resolve();

function MSWProviderInner({ children }: { children: React.ReactNode }) {
  use(mockingEnabledPromise);
  return children;
}

export function MSWProvider({ children }: { children: React.ReactNode }) {
  return <Suspense fallback={null}><MSWProviderInner>{children}</MSWProviderInner></Suspense>;
}
```

```ts
// src/api/msw/browser.ts
import { setupWorker } from "msw/browser";
import { handlers } from "./handlers";
export const worker = setupWorker(...handlers);
```

### Standalone MSW Server

Serves the same handlers as a real HTTP server for Docker deployment before the real backend exists. Uses `@mswjs/http-middleware` (devDependency) and `tsx` (devDependency) to run TypeScript directly.

```ts
// src/api/msw/server.ts
import { createServer } from "@mswjs/http-middleware";
import { handlers } from "./handlers";

const PORT = Number(process.env.PORT) || 8000;
const app = createServer(...handlers);
app.listen(PORT, () => {
  console.log(`Mock API server listening on http://localhost:${PORT}`);
});
```

Run locally: `make mock-server`. In Docker: `docker-compose.mock.yml` builds `Dockerfile.mockserver` using this entry point.

## Providers

```tsx
// src/components/providers.tsx
"use client";
import { ThemeProvider } from "next-themes";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { useState } from "react";
import { Toaster } from "sonner";
import { MSWProvider } from "@/components/msw-provider";

export function Providers({ children }: { children: React.ReactNode }) {
  const [queryClient] = useState(() => new QueryClient({
    defaultOptions: { queries: { staleTime: 60_000, retry: 1 } },
  }));

  return (
    <ThemeProvider attribute="class" defaultTheme="system" enableSystem>
      <MSWProvider>
        <QueryClientProvider client={queryClient}>
          {children}
          <Toaster richColors position="bottom-right" />
        </QueryClientProvider>
      </MSWProvider>
    </ThemeProvider>
  );
}
```

## Charts

Default: Recharts + Shadcn `<ChartContainer>` / `<ChartTooltip>` / `<ChartLegend>`. Always set `min-h-[VALUE]` on `ChartContainer`. Always enable `accessibilityLayer` on root chart. Use `satisfies ChartConfig`.

```tsx
"use client";
import { ChartContainer, ChartTooltip, ChartTooltipContent, type ChartConfig } from "@/components/ui/chart";
import { LineChart, Line, XAxis, YAxis, CartesianGrid } from "recharts";

const chartConfig = {
  consumption: { label: "Consumption", color: "var(--chart-1)" },
  production: { label: "Production", color: "var(--chart-2)" },
} satisfies ChartConfig;

export function EnergyLineChart({ data }: { data: EnergyDataPoint[] }) {
  return (
    <ChartContainer config={chartConfig} className="min-h-[300px] w-full">
      <LineChart data={data} accessibilityLayer>
        <CartesianGrid strokeDasharray="3 3" />
        <XAxis dataKey="timestamp" />
        <YAxis />
        <ChartTooltip content={<ChartTooltipContent />} />
        <Line type="monotone" dataKey="consumption" stroke="var(--color-consumption)" strokeWidth={2} />
        <Line type="monotone" dataKey="production" stroke="var(--color-production)" strokeWidth={2} />
      </LineChart>
    </ChartContainer>
  );
}
```

Chart.js: only for >5k data points or chart types missing in Recharts. Bind to Shadcn CSS vars via `getComputedStyle(document.documentElement).getPropertyValue(name)`. Document WHY in a comment.

## Dashboard Grid

Always use `<DashboardGrid>` wrapper, never react-grid-layout directly.

```tsx
// src/components/dashboard/dashboard-grid.tsx
"use client";
import { Responsive, WidthProvider } from "react-grid-layout";
import "react-grid-layout/css/styles.css";
import "react-resizable/css/styles.css";
import { useDashboardStore } from "@/stores/use-dashboard-store";

const ResponsiveGrid = WidthProvider(Responsive);

interface DashboardGridProps {
  children: React.ReactNode;
  layouts: ReactGridLayout.Layouts;
  onLayoutChange?: (layouts: ReactGridLayout.Layouts) => void;
}

export function DashboardGrid({ children, layouts, onLayoutChange }: DashboardGridProps) {
  const isEditing = useDashboardStore((s) => s.isEditingLayout);
  return (
    <ResponsiveGrid
      layouts={layouts}
      breakpoints={{ lg: 1200, md: 996, sm: 768, xs: 480 }}
      cols={{ lg: 12, md: 10, sm: 6, xs: 4 }}
      rowHeight={80}
      isDraggable={isEditing}
      isResizable={isEditing}
      onLayoutChange={(_l, all) => onLayoutChange?.(all)}
      draggableHandle=".widget-drag-handle"
    >{children}</ResponsiveGrid>
  );
}
```

### Widget Shell

```tsx
// src/components/dashboard/widget-shell.tsx
"use client";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { GripVertical } from "lucide-react";
import { useDashboardStore } from "@/stores/use-dashboard-store";

export function WidgetShell({ title, children }: { title: string; children: React.ReactNode }) {
  const isEditing = useDashboardStore((s) => s.isEditingLayout);
  return (
    <Card className="h-full">
      <CardHeader className="flex flex-row items-center gap-2 py-3">
        {isEditing && <GripVertical className="widget-drag-handle h-4 w-4 cursor-grab text-muted-foreground" />}
        <CardTitle className="text-sm font-medium">{title}</CardTitle>
      </CardHeader>
      <CardContent className="h-[calc(100%-3rem)] p-3">{children}</CardContent>
    </Card>
  );
}
```

## Forms

react-hook-form + Zod + Shadcn Form components:

```tsx
"use client";
import { useForm } from "react-hook-form";
import { zodResolver } from "@hookform/resolvers/zod";
import { z } from "zod";
import { Button } from "@/components/ui/button";
import { Form, FormControl, FormField, FormItem, FormLabel, FormMessage } from "@/components/ui/form";
import { Input } from "@/components/ui/input";
import { toast } from "sonner";

const deviceFormSchema = z.object({
  name: z.string().min(1, "Device name is required"),
  location: z.string().min(1, "Location is required"),
  type: z.enum(["solar", "wind", "grid", "battery"]),
});
type DeviceFormValues = z.infer<typeof deviceFormSchema>;

export function DeviceForm() {
  const form = useForm<DeviceFormValues>({
    resolver: zodResolver(deviceFormSchema),
    defaultValues: { name: "", location: "", type: "solar" },
  });
  function onSubmit(values: DeviceFormValues) { toast.success("Device added"); }
  return (
    <Form {...form}>
      <form onSubmit={form.handleSubmit(onSubmit)} className="space-y-4">
        <FormField control={form.control} name="name" render={({ field }) => (
          <FormItem>
            <FormLabel>Device Name</FormLabel>
            <FormControl><Input {...field} /></FormControl>
            <FormMessage />
          </FormItem>
        )} />
        <Button type="submit">Add Device</Button>
      </form>
    </Form>
  );
}
```

## Tables

Default: TanStack Table v8 + Shadcn `<Table>` primitives. AG Grid only when: server-side row model (>100k rows) + pivoting/Excel features needed. Document justification in comment.

## i18n (next-intl)

- Strings in `src/messages/{locale}.json`
- Client: `useTranslations("ns")`. Server: `getTranslations("ns")`
- Never hardcode strings. ICU format for plurals/variables.

```json
{ "dashboard": { "title": "Energy Dashboard", "editLayout": "Edit Layout",
  "widgets": { "consumption": "Energy Consumption" } } }
```

## Error Handling

Wrap routes and widgets in `<ErrorBoundary>`:

```tsx
<ErrorBoundary FallbackComponent={WidgetErrorFallback}
  onError={(error, info) => { /* send to Sentry */ }}>
  <EnergyChart data={data} />
</ErrorBoundary>
```

Configure `onUncaughtError`/`onCaughtError` in `createRoot`/`hydrateRoot`.

## Loading & Suspense

Skeletons in `loading.tsx` — mirror content structure, no spinners:

```tsx
// src/app/[locale]/(auth)/dashboard/loading.tsx
import { Skeleton } from "@/components/ui/skeleton";
import { Card, CardContent, CardHeader } from "@/components/ui/card";

export default function DashboardLoading() {
  return (
    <div className="space-y-4">
      <Skeleton className="h-8 w-48" />
      <div className="grid grid-cols-1 gap-4 md:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <Card key={i}>
            <CardHeader><Skeleton className="h-4 w-32" /></CardHeader>
            <CardContent><Skeleton className="h-[200px] w-full" /></CardContent>
          </Card>
        ))}
      </div>
    </div>
  );
}
```

Suspense + ErrorBoundary composition — ErrorBoundary outside, Suspense inside:

```tsx
<ErrorBoundary FallbackComponent={WidgetErrorFallback}>
  <Suspense fallback={<WidgetSkeleton />}>
    <EnergyChart deviceId={deviceId} />
  </Suspense>
</ErrorBoundary>
```

Granular boundaries per widget. For <500ms ops, use `useTransition` instead.

## Accessibility

Semantic HTML: `<header>`, `<main>`, `<nav>`, `<section>`, `<aside>`, `<footer>`, `<button>`, `<form>`+`<label>`+`<fieldset>`. ARIA only when semantics don't suffice. Never duplicate native semantics. Every `<input>` needs `<label htmlFor>`. `aria-describedby` for error messages. `aria-live="polite"` for dynamic regions.

Keyboard: all interactive elements reachable via Tab. Custom components handle `onKeyDown`. Never `outline-none` without `focus-visible:ring-2`.

Charts: always `accessibilityLayer` on Recharts root.

Never disable `eslint-plugin-jsx-a11y` rules.

## Responsive Design

Mobile-first: `grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4`.

Breakpoints: sm=640 md=768 lg=1024 xl=1280 2xl=1536. Custom via `@theme` only when needed.

Container queries for resizable widgets: `@container` + `@md:grid-cols-2 @lg:grid-cols-3`.

## Dark Mode

Shadcn tokens: `bg-background`, `text-foreground`, `border`, `muted`, `accent`. Charts: `var(--chart-1)` through `var(--chart-5)`. Never hardcode colors. Theme toggle in top nav on every page.

## Code Quality

### Quality gate

`make quality` is the single comprehensive verification command. It runs:

1. `pnpm lint --max-warnings 0` — ESLint hard gate (zero warnings allowed)
2. `pnpm typecheck` — TypeScript strict mode (`tsc --noEmit`)

Always run `make quality` before declaring a task done. A task is not complete until `make quality` exits 0.

### SonarQube (mandatory)

SonarQube runs on the CI pipeline and as part of `make quality`. The gate is **zero-tolerance**: any open issue or hotspot fails the build. To unblock:

1. **Fix the finding in code** (preferred)
2. Add `// NOSONAR <one-line justification>` inline for verified false positives
3. Add a `sonar.issue.ignore.multicriteria` block in `sonar-project.properties` with a comment explaining why

Credentials: `SONAR_HOST_URL` and `SONAR_TOKEN` in `.env`. Project key: `wat-dashboard`. Server: `http://192.168.110.60:9090/sonarqube`.

Read `.sonar/issues.json` for the full payload. Never call the SonarQube HTTP API directly.

### qlty (infrastructure scanners)

`.qlty/qlty.toml` configures non-frontend scanners: Dockerfile (hadolint, checkov, trivy), secrets (gitleaks), supply chain (osv-scanner), shell (shellcheck, shfmt), YAML (yamllint), Markdown (markdownlint). Frontend lint and type-checking run via pnpm, not qlty.

### Linting & Formatting

ESLint: `next/core-web-vitals` + `@typescript-eslint/recommended-type-checked` + `eslint-plugin-jsx-a11y`. Prettier: implicit via ESLint config (no separate `.prettierrc` — use `eslint-config-prettier` to avoid conflicts).

Pre-commit: Husky + lint-staged. Runs `eslint --fix` + `tsc --noEmit` on staged files only.

```json
// package.json (partial)
{
  "lint-staged": {
    "*.{ts,tsx}": ["eslint --fix --max-warnings 0", "prettier --write"],
    "*.css": ["prettier --write"]
  }
}
```

Commit messages: Conventional Commits format — `feat:`, `fix:`, `refactor:`, `chore:`, `docs:`, `test:`, `style:`, `perf:`. Scope optional: `feat(dashboard): add widget drag-and-drop`. Enforced via `commitlint` + `@commitlint/config-conventional`.

### TypeScript

Strict mode enabled. No `any` (use `unknown` + narrowing). `interface` for objects, `type` for unions. `satisfies` for constants. `as const` for literals. No `@ts-ignore` — use `@ts-expect-error` with explanation if unavoidable. Enable `noUncheckedIndexedAccess`.

### Exports & Imports

Named exports only (except Next.js page/layout/loading/error defaults). No barrel files (`index.ts` re-exports). Direct imports from source. Import sorting enforced via `eslint-plugin-import` `order` rule (groups: builtin → external → internal → relative → type).

### Hygiene

No `console.log` in commits (use a `logger` utility or remove before commit). No commented-out code. No `eslint-disable` without justification comment on the line above. Never disable `jsx-a11y` rules. No unused imports or variables (`@typescript-eslint/no-unused-vars` with `argsIgnorePattern: "^_"`). Max one component per file. Keep files under 300 lines — split if larger.
