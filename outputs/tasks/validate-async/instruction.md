# Implement: Add .validate() and .validateAsync() to Zod Classic

## Context

You are working in a clean checkout of `colinhacks/zod`, a TypeScript schema-validation library, at commit `cafbee4772ef481611fef6f5fb9ed9a1b9597069`. The repository builds and its full test suite passes at this commit.
Add the feature described below without breaking existing behavior.

## Requirement

- Add .validate() and .validateAsync() to Zod Classic.
- feat(v4): add .validate() and .validateAsync() methods to Zod Classic.
- z.validate(schema, data) has existed as a top-level function since 4.5, but there was no method form. Add both to the classic ZodType, delegating to the same core functions.
- .validate() keeps the type-guard: it narrows to core.input, so a this-based predicate on the interface. ProtoOf erases the predicate when it maps the interface onto the member table, so the implementation entry is a plain boolean return with no cast.
- Classic only. zod/mini stays function-based and is byte-identical: both mini treeshake fixtures measure 3001 and 4576 gz, unchanged. The classic zod-object fixture grows 176 B gz (25113 -> 25289), because the prototype reference now retains the validate implementation that a classic bundle previously shook out. Schema footprint and dict-mode are unchanged, and the prototype descriptor surface gains only the two new accessors.
- docs: lead the validate section with the method form.
- basics.mdx told classic users to reach for the top-level function, which is no longer the shortest path now that the method exists. The function is still named once, since it is what zod/mini uses.
- Drop the async wrapper on validateAsync, and lead the docs with the mini form.
- validateAsync only forwarded a promise, so async bought a second promise and a microtask hop for nothing: 64.3 ns against 31.9 ns per call, interleaved and warmed, min of 9 rounds. safeParseAsync has the same removable wrapper, which is left alone here.
- The bundle is not part of it — the keyword is a byte or two after gzip, and the fixtures move ±1 B.
- basics.mdx names the top-level form in the sentence that introduces the method, rather than after the example, so a Zod Mini reader does not copy a method their import does not have.

## Acceptance criteria

- the validate method matches the top-level function.
- the validate method narrows to the input type.
- the validate method takes a params argument.
- the validateAsync method handles async schemas the method form throws on.
- zod/mini has no validate method.

## Constraints

- Implement the feature in the library source under `packages/zod/src/`.
- Do not modify, delete, or bypass any test files.
- Keep the complete existing test suite green; no regressions are accepted.
- Do not add network calls, credentials, or external services.
- Do not change the package version or unrelated packages.
