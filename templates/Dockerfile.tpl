FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git clone --quiet REPO_URL /app \
 && git -C /app checkout --quiet BASE_COMMIT \
 && pnpm install --silent \
 && pnpm build
