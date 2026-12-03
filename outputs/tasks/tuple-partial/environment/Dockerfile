FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git clone --quiet https://github.com/colinhacks/zod.git /app \
 && git -C /app checkout --quiet 97edaf7dc4055935514de69dbd646c2fbe78b0f6 \
 && pnpm install --silent \
 && pnpm build
