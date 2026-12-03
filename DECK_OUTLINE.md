# Submission deck outline (paste into the provided template)

**Team:** Byte brigade · **Track:** Coding Task Factory · **Repo:** colinhacks/zod

1. **Problem** — AI coding systems need realistic, automatically verifiable feature
   tasks; hand-written tasks do not scale.
2. **Why zod** — complex TypeScript type-inference library; features span recursive
   types, memoization, AOT compilation and async APIs — a hard, credible benchmark.
3. **Idea** — replay real upstream feature commits backwards: the diff is the oracle,
   upstream tests are the verifier, the commit message/docs are the requirement.
4. **Pipeline** — clone → mine → `base=C^1` → source-only patch → upstream tests →
   derive F2P/P2P with vitest → assemble instruction/task.toml/Dockerfile → validate
   nop/oracle → mutate → emit five packages.
5. **Harbor compliance** — schema 1.4, `instruction.md`, `solution/solve.sh`,
   `tests/test.sh` writing `/logs/verifier/reward.txt`, `environment/Dockerfile`,
   full 40-char `base_commit`, MIT license.
6. **Results** — five tasks: official Harbor nop 0.0 / oracle 1.0 with zero exceptions;
   F2P 4–10, P2P 2103–2703, mutation detected in all five; base suite fully green at
   every starting commit; point to `outputs/harbor_validation.json`, `outputs/validation.json`
   and evidence logs.
7. **Demo** — play `outputs/demo/voiceover-demo.mp4` (ElevenLabs voiceover): generate
   one task, show the package tree and `instruction.md`, show nop vs oracle rewards,
   show a mutant reward, then show the five-task summary.
8. **Design choices** — no LLM in critical path, source-only oracle, hidden tests,
   auto-reject invalid tasks, deterministic git replay.
9. **Limits / next** — official Docker-host `harbor run`, optional LLM instruction
   polish, generalize with `--discover`.
