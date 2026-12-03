# Commit2Task — TypeScript Coding Task Factory (Innodata AI Hackathon)

A reusable, deterministic pipeline that turns complex upstream feature commits from
**colinhacks/zod** into five distinct Harbor 0.25.x task packages. Built for Track 1:
a *factory*, not hand-made tasks.

## Why zod, and why replay commits?

zod is a TypeScript type-inference and schema-validation library — substantially more
complex than a CLI toolkit. Its features span recursive types, runtime memoization,
AOT compilation and async parsing APIs.

No model invents features, code or tests. Each task is derived from a real upstream
feature commit `C`:

| Artifact | Source | Why trustworthy |
| --- | --- | --- |
| `base_commit` | `C^1` | real mainline commit where the full suite is green |
| `solution/feature.patch` | `git diff base C -- packages/zod/src` (no tests) | proven to implement the feature upstream |
| `tests/` | upstream vitest tests from `C`, hidden from the agent | proven to pass after the patch |
| `instruction.md` | commit message + docs diff + upstream `it(...)` names | human-written, user-facing requirements |
| F2P / P2P | vitest run before/after patch | SWE-bench-style node IDs, reproducible |

## Run it

```bash
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
npm install --prefix .tools pnpm@10.12.1
.venv/bin/python -m commit2task --limit 5
```

Flags: `--only <slug>`, `--discover` (mine feature commits from git history), `--out <dir>`.

## Layout

```
commit2task/            generator + pinned feature config
templates/              Dockerfile, task.toml, solve.sh, test.sh, grade.py, vitest config
outputs/tasks/<slug>/   five generated Harbor packages with evidence
outputs/validation.json validation matrix + mutation results
.cache/zod              local clone (gitignored)
```

## Generated package

```
<slug>/
├── instruction.md
├── task.toml                  # schema 1.4, base_commit, source_commit, MIT license
├── environment/Dockerfile     # node:22-slim + pnpm + git clone/checkout + pnpm install/build
├── solution/{solve.sh,feature.patch}
└── tests/
    ├── test.sh                # runs grade.py
    ├── grade.py               # pnpm exec vitest, junit parsing, reward file
    ├── vitest.task.config.ts  # single-project config (no duplicate suites)
    ├── fail_to_pass.json / pass_to_pass.json
    └── feature_tests/         # upstream tests, uploaded to /tests by Harbor
```

## Validation (Docker-free local replay)

| Task | nop | oracle | F2P | P2P | mutant reward |
| --- | --- | --- | --- | --- | --- |
| deep-partial-in-out | 0.0 | 1.0 | 10 | 2103 | 0.5 |
| tuple-partial | 0.0 | 1.0 | 4 | 2585 | 0.25 |
| is-valid-async | 0.0 | 1.0 | 6 | 2590 | 0.17 |
| symbol-keys | 0.0 | 1.0 | 9 | 2512 | 0.89 |
| validate-async | 0.0 | 1.0 | 4 | 2703 | 0.0 |

All five `task.toml` files validate against the JSON schema from `harbor tasks schema`
(Harbor 0.25.0). The pipeline also asserts that the **entire** base test suite is green
at each `base_commit` before accepting a task. Evidence logs live in `outputs/tasks/<slug>/evidence/`.

**Official Harbor 0.25.0 containerized jobs were also run for all five tasks** using
`harbor run -p <task_dir> -a nop|oracle -k 1 -o <out_dir> --no-delete -y`: every task
scored **0.0 on nop and 1.0 on oracle, with zero exceptions**. Full job logs and a
summary are in `outputs/harbor/` and `outputs/harbor_validation.json`.

Docker on this machine was provided by `colima` (`colima start --vm-type=vz`), the
Docker CLI, and Docker Compose v2. The task Dockerfile fetches only the required commit
to keep builds fast and installs `ca-certificates` and `python3` for the verifier.

The walkthrough demo video is `outputs/demo/voiceover-demo.mp4` — the screen recording
with an ElevenLabs-generated voiceover added in Studio (Eleven v4, Alice voice). The
recording script is `DEMO.md`.

See `TECHNICAL.md`, `DECK_OUTLINE.md`, `DEMO.md`.
