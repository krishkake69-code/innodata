FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git clone --quiet https://github.com/colinhacks/zod.git /app \
 && git -C /app checkout --quiet d4108872383318e67c372eb7316244154ccda19b \
 && pnpm install --silent \
 && pnpm build
