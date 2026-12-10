FROM node:20.12.2-slim AS deps
ENV CYPRESS_INSTALL_BINARY=0 SKIP_SIMPLE_GIT_HOOKS=1 PNPM_HOME=/pnpm
RUN corepack enable
WORKDIR /app
COPY . .
RUN --mount=type=cache,id=pnpm,target=/pnpm/store pnpm install --frozen-lockfile

# The api image also runs one-off jobs: migrations (pnpm -F @earthworm/db init:ci)
# and the course seed (pnpm db:upload), so it keeps dev dependencies such as tsx.
FROM deps AS api
RUN pnpm build:server
WORKDIR /app/apps/api
ENV NODE_ENV=prod
EXPOSE 3001
CMD ["node", "dist/src/main"]

FROM deps AS client-build
ARG API_BASE
ARG LOGTO_ENDPOINT
ARG LOGTO_APP_ID
ARG BACKEND_ENDPOINT
ARG LOGTO_SIGN_IN_REDIRECT_URI
ARG LOGTO_SIGN_OUT_REDIRECT_URI
ARG HELP_DOCS_URL=""
RUN printf '%s\n' \
      "API_BASE=$API_BASE" \
      "LOGTO_ENDPOINT=$LOGTO_ENDPOINT" \
      "LOGTO_APP_ID=$LOGTO_APP_ID" \
      "BACKEND_ENDPOINT=$BACKEND_ENDPOINT" \
      "LOGTO_SIGN_IN_REDIRECT_URI=$LOGTO_SIGN_IN_REDIRECT_URI" \
      "LOGTO_SIGN_OUT_REDIRECT_URI=$LOGTO_SIGN_OUT_REDIRECT_URI" \
      "HELP_DOCS_URL=$HELP_DOCS_URL" > apps/client/.env.prod \
 && pnpm build:client

FROM caddy:2-alpine AS web
COPY deploy/Caddyfile.web /etc/caddy/Caddyfile
COPY --from=client-build /app/apps/client/.output/public /srv
