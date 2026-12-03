FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git clone --quiet https://github.com/colinhacks/zod.git /app \
 && git -C /app checkout --quiet 78b523f0e81c0f19939cd8ffeb945ebca76d1d2f \
 && pnpm install --silent \
 && pnpm build
