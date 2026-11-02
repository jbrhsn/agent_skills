# syntax=docker/dockerfile:1
FROM node:__NODE__-slim AS deps
WORKDIR /app
COPY package.json pnpm-lock.yaml pnpm-workspace.yaml ./
# pnpm version is pinned by package.json "packageManager"; no lifecycle scripts in images.
# hadolint ignore=DL3016
RUN npm install -g "$(node -p "require('./package.json').packageManager")" \
 && pnpm install --prod --frozen-lockfile --ignore-scripts

FROM node:__NODE__-slim
WORKDIR /app
ENV NODE_ENV=production
COPY --from=deps /app/node_modules ./node_modules
COPY package.json ./
COPY src ./src
USER 1000
EXPOSE 3000
HEALTHCHECK --interval=30s --timeout=3s \
  CMD ["node", "-e", "fetch('http://127.0.0.1:3000/health').then(r => process.exit(r.ok ? 0 : 1), () => process.exit(1))"]
# Node strips the TypeScript types at load time: no build step.
CMD ["node", "src/index.ts"]
