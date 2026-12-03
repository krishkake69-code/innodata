FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates python3 \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git init /app \
 && git -C /app remote add origin https://github.com/colinhacks/zod.git \
 && git -C /app fetch --depth 1 origin 4e1720c80e65a6f2c8d1f9fc9da0ba3a1a4c9d86 \
 && git -C /app checkout --quiet FETCH_HEAD \
 && pnpm install --silent
