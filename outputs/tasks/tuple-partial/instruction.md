# Implement: Make a tuple's items optional with .partial()

## Context

You are working in a clean checkout of `colinhacks/zod`, a TypeScript schema-validation library, at commit `97edaf7dc4055935514de69dbd646c2fbe78b0f6`. The repository builds and its full test suite passes at this commit.
Add the feature described below without breaking existing behavior.

## Requirement

- Make a tuple's items optional with .partial().
- Calling .partial() on a tuple wraps every item in .optional(), and z.partial() accepts a tuple in Mini. The parse path already handled optional items — a tuple derives its minimum arity from each item's optin/optout and truncates the tail for absent optional slots — so this is only the mapping, and core/schemas.ts has a zero-line diff. A partialed tuple parses and emits the same JSON Schema as one written with .optional() by hand.
- Rest is left alone. Its elements are already arity-optional, so wrapping it would only admit an explicit undefined in the variadic tail.
- Refinements are rejected, matching .partial() on objects, .extend() and .merge(). Carrying them across would run a refinement authored against the full arity on a shorter array, and .refine(([a]) => a.length > 0) threw a TypeError straight out of safeParse.
- The tuple's methods move onto the lazy-prototype install the other classic types use, so rest stops costing an own property and every tuple is 64 B smaller. Bundle cost is zero for a classic bundle without tuples and for a Mini bundle that never calls partial, +67 B gzipped for Mini callers of partial, and +88 B for any classic bundle containing a tuple — the method factory carries both bodies, so that last one is not opt-in.
- An index mask is deliberately out, since z.tuple([a, b.optional()]) already says it in fewer characters, and so is .exactPartial() for tuples.

## Acceptance criteria

- partial.
- partial leaves rest alone.
- partial rejects a tuple carrying refinements.
- z.partial on a tuple.

## Constraints

- Implement the feature in the library source under `packages/zod/src/`.
- Do not modify, delete, or bypass any test files.
- Keep the complete existing test suite green; no regressions are accepted.
- Do not add network calls, credentials, or external services.
- Do not change the package version or unrelated packages.
