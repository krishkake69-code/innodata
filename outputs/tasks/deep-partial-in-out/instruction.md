# Implement: Recursive deepPartial with runtime z.input/z.output

## Context

You are working in a clean checkout of `colinhacks/zod`, a TypeScript schema-validation library, at commit `4e1720c80e65a6f2c8d1f9fc9da0ba3a1a4c9d86`. The repository builds and its full test suite passes at this commit.
Add the feature described below without breaking existing behavior.

## Requirement

- Recursive deepPartial with runtime z.input/z.output.
- Reintroduces a deep-partial utility for v4, plus runtime counterparts to the type-level z.input / z.output.
- z.deepPartial(schema) makes every nested object's properties optional, recursing through arrays, tuples, unions, records and wrappers. The return type is structural, so .shape / .extend / .pick still work on the result. A discriminated union degrades to a plain union, since an optional discriminator defeats the discriminated lookup. - z.input(schema) / z.output(schema) replace every pipe in a schema with its input or output side, reaching codecs nested anywhere in the tree — which .in / .out cannot.
- Both are built on a def.type-dispatched traversal in core/ that is deliberately not exported. It returns $ZodType rather than inferring the rewrite, so the contract is not settled enough to freeze as public API.

## Acceptance criteria

- makes shallow object optional.
- makes nested object optional at every level.
- recurses through arrays.
- recurses through tuples and rest.
- recurses through unions.
- recurses through optional/nullable wrappers.
- terminates on recursive (lazy) schemas.
- preserves primitives at leaves.
- keyof preserved on output type.
- preserves ZodObject structural type.
- recursive self-reference (via getter) is typeable (no TS depth explosion).
- preserves ZodArray / ZodTuple / ZodUnion wrappers.
- 3-level deep nesting.
- discriminated union: degrades to plain union (discriminator becomes optional).
- intersection.
- record / map / set value schemas are recursed.
- wrapper composition (optional + default + readonly).
- transform standalone is left untouched.
- pipe input and output are both recursed.
- tuple elements stay required — only *objects inside* become partial.

## Constraints

- Implement the feature in the library source under `packages/zod/src/`.
- Do not modify, delete, or bypass any test files.
- Keep the complete existing test suite green; no regressions are accepted.
- Do not add network calls, credentials, or external services.
- Do not change the package version or unrelated packages.
