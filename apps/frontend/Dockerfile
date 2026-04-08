FROM node:20.20-alpine3.23 AS base

WORKDIR /app

FROM base AS deps

COPY package.json package-lock.json ./

RUN npm ci

FROM base AS build

ARG NEXT_PUBLIC_API_BASE_URL
ARG FRONTEND_PORT=3000

ENV NEXT_PUBLIC_API_BASE_URL=${NEXT_PUBLIC_API_BASE_URL}
ENV PORT=${FRONTEND_PORT}

COPY --from=deps /app/node_modules ./node_modules
COPY . .

RUN npm run build

FROM base

ENV NODE_ENV=production

ARG NEXT_PUBLIC_API_BASE_URL
ARG FRONTEND_PORT=3000

ENV NEXT_PUBLIC_API_BASE_URL=${NEXT_PUBLIC_API_BASE_URL}
ENV PORT=${FRONTEND_PORT}

COPY --from=build /app/package.json ./package.json
COPY --from=build /app/package-lock.json ./package-lock.json
COPY --from=build /app/.next ./.next
COPY --from=build /app/public ./public
COPY --from=build /app/node_modules ./node_modules

EXPOSE ${PORT}

CMD ["sh", "-c", "npm run start -- --hostname 0.0.0.0 --port ${PORT}"]
