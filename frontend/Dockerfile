# ---------------------------------------------------------------------------
# Frontend Dockerfile — multi-stage build for Next.js (standalone output).
#
# Stage 1 (deps):    install node_modules with a cached layer.
# Stage 2 (builder): build the Next.js app into .next/standalone.
# Stage 3 (runner):  minimal runtime image containing only the standalone
#                    server + static assets, run as a non-root user.
# ---------------------------------------------------------------------------

# ------------------------------- deps --------------------------------------
FROM node:22-alpine AS deps
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci

# ------------------------------ builder ------------------------------------
FROM node:22-alpine AS builder
WORKDIR /app
ENV NEXT_TELEMETRY_DISABLED=1
COPY --from=deps /app/node_modules ./node_modules
COPY . .
RUN npm run build

# ------------------------------ runner -------------------------------------
FROM node:22-alpine AS runner
WORKDIR /app
ENV NODE_ENV=production \
    NEXT_TELEMETRY_DISABLED=1 \
    PORT=3000 \
    HOSTNAME=0.0.0.0

# Run as an unprivileged user (least-privilege principle).
RUN addgroup --system --gid 1001 nodejs \
    && adduser --system --uid 1001 nextjs

# Copy only what the standalone server needs.
COPY --from=builder /app/public ./public
COPY --from=builder --chown=nextjs:nodejs /app/.next/standalone ./
COPY --from=builder --chown=nextjs:nodejs /app/.next/static ./.next/static

USER nextjs

EXPOSE 3000

CMD ["node", "server.js"]
