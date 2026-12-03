FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git clone --quiet https://github.com/colinhacks/zod.git /app \
 && git -C /app checkout --quiet 4e1720c80e65a6f2c8d1f9fc9da0ba3a1a4c9d86 \
 && pnpm install --silent \
 && pnpm build
