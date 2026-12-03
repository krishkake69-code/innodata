# Implement: Support declared symbol keys in z.object()

## Context

You are working in a clean checkout of `colinhacks/zod`, a TypeScript schema-validation library, at commit `d4108872383318e67c372eb7316244154ccda19b`. The repository builds and its full test suite passes at this commit.
Add the feature described below without breaking existing behavior.

## Requirement

- Support declared symbol keys in z.object().
- fix: preserve symbol-keyed properties in object schema output (#2734).
- style: single-line fastpass condition.
- feat(v4): support declared symbol keys in z.object().
- Reworks the approach so the feature costs string-only objects nothing.
- The original change scanned every parsed input with getOwnPropertySymbols inside handleCatchall. That is the expensive half: it runs on every parse of every strict/loose/catchall object, symbols present or not, and measured +16-44% on z.strictObject depending on shape size. It also served only *undeclared* symbols, which is not what #2734 asks for — both reporters there declare the symbol in the shape and want it validated.
- So handleCatchall is left alone and only declared keys are supported. Those are static, known when the schema is built, so nothing is added to the parse path at all.
- normalizeDef collects the shape's symbol keys once. allKeys aliases keys outright when there are none, so a string-only shape keeps one array. - The JIT fastpass reaches a declared symbol through a syms array bound as an extra parameter, since a symbol has no source literal but is a static constant. A string-only shape never gets that parameter, so its generated function is unchanged. The fastpass is no longer disabled for such schemas. - The AOT compiler hoists each declared symbol via addConstant, which dedupes by identity. - pick/omit/partial/required walk the shape and mask with Reflect.ownKeys; for...in skipped symbols, so a declared symbol key survived the spread but was never transformed. - A symbol key has no JSON Schema equivalent, so toJSONSchema now reports it through the unrepresentable mechanism instead of dropping it while still emitting additionalProperties: false.
- An undeclared symbol key remains ignored, exactly as before this change.
- Also drops two public type changes the reworked approach does not need: the symbol index signature on $ZodShape (verified to infer identically without it) and widening $ZodIssueUnrecognizedKeys.keys to PropertyKey[].
- perf(v4): keep the symbol-key support off the retained-heap and parse paths.
- Three memory regressions found by measuring retained heap per object schema after first parse, which is where normalizeDef's lazy work actually lands.
- The closure returned by generateFastpass captures its entire scope, so a keyExpr helper closure and a baseArgs array were retained for every object schema's lifetime: +328 bytes each. Inlined both at their single use sites. - Object.getOwnPropertySymbols returns a fresh empty array per schema: +56 bytes each. Shared one NO_SYMBOL_KEYS for every string-only shape. - Dropping the symbolKeys field from the normalized def (the JIT derives it from allKeys, which is the string keys followed by the symbol keys) took the rest.
- Net per object schema, after first parse: z.object() +8 bytes, z.strictObject() +32, zod/mini exactly 0 -- down from +384/+384/+56.
- test(v4): raise the zod-mini-object bundle ceiling for symbol-key support.

## Acceptance criteria

- parses and validates a declared symbol key.
- reports an invalid symbol value at the symbol.
- honours optionality and defaults on a symbol key.
- a declared symbol key survives strict and loose.
- an undeclared symbol key is ignored, not passed through or flagged.
- builder methods reach symbol keys.
- a cycle through a symbol key is detected like a string-keyed one.
- extend.
- a symbol key is unrepresentable in JSON Schema.
- rejects a non-schema value under a symbol key.

## Constraints

- Implement the feature in the library source under `packages/zod/src/`.
- Do not modify, delete, or bypass any test files.
- Keep the complete existing test suite green; no regressions are accepted.
- Do not add network calls, credentials, or external services.
- Do not change the package version or unrelated packages.
