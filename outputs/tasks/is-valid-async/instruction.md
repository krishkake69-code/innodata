# Implement: Add z.isValid and z.isValidAsync

## Context

You are working in a clean checkout of `colinhacks/zod`, a TypeScript schema-validation library, at commit `749f545233d7035250620b92e4fc1afcc1bc2f99`. The repository builds and its full test suite passes at this commit.
Add the feature described below without breaking existing behavior.

## Requirement

- Add z.isValid and z.isValidAsync.
- Adds z.isValid(schema, value) and z.isValidAsync(schema, value): standalone boolean validation, exported from Zod, Zod Mini, and Zod Core. The return type is a guard on the schema's input type, which stays sound under transforms.
- ``ts z.isValid(z.string(), "hi"); // true, and narrows to string z.isValid(Player, { username: 42 }); // false — no ZodError is ever built ``.
- On a compiled schema, isValid answers directly from the compiled fast path: compile() stashes the fast-path function and the runtime fallback on _zod.bag (the same caching spot getDiscriminatedOption uses), and the fallback call carries the compiler's fallback flag, so user callbacks keep the existing at-most-twice bound on invalid input. The parse module mirrors the compiler's registry sentinels via Symbol.for rather than importing it, so nothing new is retained in bundles that don't use it.
- The motivation is boolean-only validation on hot paths — accepting or rejecting input without needing the parsed value — which is also the contract of the assert categories in cross-library benchmarks.
- Three axes, measured on the moltar fixture with an interleaved min-of-rounds harness (ratios are the meaningful part; the machine was loaded).
- | | ops/sec | | --- | --- | | z.isValid, compiled schema | 45.3M | | compiled.safeParse().success | 52.1M | | z.isValid, uncompiled | 12.5M | | uncompiled safeParse().success | ~9.8M |.
- An earlier draft stored the fast-path references as properties on the wrapped run function; custom properties push function objects into slow storage and it measured 28M. Moving them to the bag recovered fast-mode reads.
- Bundle: 0 bytes on every treeshake fixture — the two Symbol.for mirrors needed @__PURE__ annotations, without which the mini fixtures grew 2 gzipped bytes; bundle-size.test.ts ceilings are unchanged. Memory: two bag entries on compiled schemas only; instance-footprint.test.ts is unchanged.
- Docs get a short section under parsing in basics.mdx.

## Acceptance criteria

- isValid answers like safeParse.success.
- isValid runs transforms and refinements for the verdict only.
- isValid narrows to the input type.
- isValid throws on async schemas; isValidAsync handles them.
- isValid agrees with the compiled fast path and keeps the callback bound.
- isValid is exported from zod/mini.

## Constraints

- Implement the feature in the library source under `packages/zod/src/`.
- Do not modify, delete, or bypass any test files.
- Keep the complete existing test suite green; no regressions are accepted.
- Do not add network calls, credentials, or external services.
- Do not change the package version or unrelated packages.
