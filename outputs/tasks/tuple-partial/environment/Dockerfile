FROM node:22-slim

RUN apt-get update \
 && apt-get install -y --no-install-recommends git ca-certificates python3 \
 && rm -rf /var/lib/apt/lists/*

RUN corepack enable && corepack prepare pnpm@10.12.1 --activate

WORKDIR /app

RUN git init /app \
 && git -C /app remote add origin https://github.com/colinhacks/zod.git \
 && git -C /app fetch --depth 1 origin 97edaf7dc4055935514de69dbd646c2fbe78b0f6 \
 && git -C /app checkout --quiet FETCH_HEAD \
 && pnpm install --silent
