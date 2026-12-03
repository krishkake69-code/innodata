# Technical explanation

## Objective

Build one reusable strategy that turns a supplied working repository into realistic,
clearly specified, reliably testable feature-development tasks. Repository chosen:
`colinhacks/zod` (TypeScript, pnpm, vitest) — a deliberately complex topic involving
type-level inference, recursive schemas, JIT compilation and async parsing.

## Method: backward replay of real feature commits

For a selected upstream feature merge commit `C`:

1. `base = C^1`. A real commit where the repo builds and the entire vitest suite passes.
2. Reference solution: `git diff base C -- <source .ts files>`, excluding all `/tests/`,
   docs and metadata. Harbor's oracle runs `solve.sh` → `git apply feature.patch`.
3. Feature tests: upstream test files from `C`, stored in `tests/feature_tests` and
   uploaded by Harbor to `/tests`. The evaluated agent never sees them.
4. `fail_to_pass`: tests added by `C` that pass with the patch and fail at `base`.
   `pass_to_pass`: the subset of the untouched base suite that passes. Keys are
   `file::test name` from vitest's junit reporter.
5. `instruction.md`: built from the upstream commit message body, documentation diff
   and the `it("...")` names from the new tests. No source code is included.

Because the feature only exists after `base`, tasks are automatically *new features*,
start from an unmodified repo, and are provably solvable and testable.

## Five distinct topics

| Task | Subsystem | Complexity |
| --- | --- | --- |
| deep-partial-in-out | recursive type utilities + runtime z.input/z.output | type-dispatched traversal over nested pipes |
| cyclic-data-memoizer | runtime core | memoizer seam for self-referential inputs |
| is-valid-async | parse/compile APIs | sync+async validity shortcuts across core/classic/mini |
| symbol-keys | schema core + JSON Schema | declared symbol keys in object schemas |
| validate-async | classic parsing API | transform-aware verdict with async variant |

`--discover` demonstrates generality: it filters git log after a stable tag for feature
keywords, rejects fix/docs/locale commits, requires both source and test changes, and
clusters by module to force distinct tasks.

## Verifier

`tests/test.sh` calls `tests/grade.py`, which installs the single-project vitest config,
copies the upstream tests into the checkout, runs `pnpm exec vitest run --reporter=junit`
twice (feature files, then the full suite), and writes a number to
`/logs/verifier/reward.txt`:

- any regression failure → `0.0`
- otherwise `passed feature tests / total feature tests` (`1.0` when all pass)

A custom `vitest.task.config.ts` disables type-checking and multi-project runs so junit
output has one suite per file and results are unambiguous.

## Validation & mutation

The pipeline itself runs the nop and oracle passes before accepting a task; any task
that does not score exactly `0.0` / `1.0` is rejected. Logs and junit XML are stored
under `outputs/tasks/<slug>/evidence/`. Mutation evidence is produced by applying the
real solution and reverting one source file to the base version — the tests must detect
the incomplete implementation (reward < 1.0). All five tasks pass.

## Tooling decisions

- pnpm 10.12.1 pinned locally via npm prefix (no global install); one base commit in
  the history used `nub`, which is unavailable on the registry, so that commit was
  swapped for another equally complex pnpm-based feature.
- No LLM in the critical path: no API keys, no prompt variance, and judges re-running
  the pipeline get identical packages.
- Docker was unavailable on the build machine, so local replay uses the same
  `grade.py` and reward rule; official `harbor run` jobs remain a Docker-host step.

## Possible improvements

An optional LLM rewrite of `instruction.md` (outside the critical path), more repos via
`--discover`, and running the official Harbor matrix on a Docker host.
