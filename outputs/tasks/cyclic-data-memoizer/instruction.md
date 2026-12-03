# Implement: Parse inputs containing reference cycles with a memoizer

## Context

You are working in a clean checkout of `colinhacks/zod`, a TypeScript schema-validation library, at commit `78b523f0e81c0f19939cd8ffeb945ebca76d1d2f`. The repository builds and its full test suite passes at this commit.
Add the feature described below without breaking existing behavior.

## Requirement

- Parse inputs containing reference cycles with a memoizer.
- Today a cyclic input is a RangeError, safeParse included, so it isn't even catchable through the result.
- Core gains a $ZodMemoizer seam: a container asks the injected memoizer for the object it is about to build into. Classic injects one per container instance; zod/mini injects nothing and links none of this. Core's whole share is one interface, one _zod field, one changed allocation line per container, and one line in runChecks -- the memoizer is read once at construction, so a schema without one runs exactly the code it runs today, and the JIT emits byte-identical output for it.
- Everything else lives in core/memoizer.ts, which nothing references unless a layer asks for it. It registers the real output object before any child is parsed, so a reference back to the same input resolves to it with nothing to copy. The lookup is keyed on (schema, input), which is what makes mutual recursion sound: a node validated against two schemas gets an output per schema. A repeat visit returns without reaching core, which also stops the node's checks running against a half-built value. A cycle closing through a transform throws ZodCyclicError. A schema that cannot re-enter itself removes the interceptor on its first parse.

## Acceptance criteria

- parses a self-referential object and preserves identity.
- validates a node against every schema that reaches it.
- breaks cycles through every container.
- checks run once per node and never against a half-built object.
- reports a failing check inside a cycle.
- reports an invalid value inside a cycle once, at its own path.
- rejects a cycle that closes through a transform.
- leaves a transform that is not on the cycle alone.
- encodes through a cycle.
- keeps separate parses independent.
- parses a cycle asynchronously.
- a non-recursive schema still copies a shared reference twice.
- a recursive schema shares one output node per input node.
- sync and async agree on a shared reference.
- a cycle through .readonly() keeps the node intact.
- a cycle through z.intersection validates but does not mirror the graph.
- keeps two cycles and a shared node distinct in one input.
- closes a cycle through a Map key and a Set member.
- does not mutate the input, and tolerates a frozen one.
- keys identity on the schema, not just the input.

## Constraints

- Implement the feature in the library source under `packages/zod/src/`.
- Do not modify, delete, or bypass any test files.
- Keep the complete existing test suite green; no regressions are accepted.
- Do not add network calls, credentials, or external services.
- Do not change the package version or unrelated packages.
