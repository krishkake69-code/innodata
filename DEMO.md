# Walkthrough

Final video with ElevenLabs voiceover: `outputs/demo/voiceover-demo.mp4`.
The on-screen steps recorded in it are below.

```bash
# 1. Generate one task from a complex zod feature
rm -rf outputs/tasks/validate-async
.venv/bin/python -m commit2task --only validate-async --limit 1

# 2. Show the generated Harbor package
find outputs/tasks/validate-async -maxdepth 3 -type f | sort
cat outputs/tasks/validate-async/task.toml
cat outputs/tasks/validate-async/instruction.md

# 3. Show the validation rewards
cat outputs/tasks/validate-async/evidence/nop/reward.txt      # 0.0
cat outputs/tasks/validate-async/evidence/oracle/reward.txt   # 1.0
cat outputs/tasks/validate-async/evidence/mutant-0/reward.txt # < 1.0

# 4. Show all five results (local replay + official Harbor matrix)
cat outputs/validation.json
cat outputs/harbor_validation.json
```

Talking points:
- Base commit is the parent of a real upstream feature commit; the full suite is green there.
- Oracle patch is source-only; upstream tests are hidden from the agent.
- Requirements come from the commit message, docs and test names — no invented code.
- Verifier writes a fractional reward; regressions gate it to zero.
- Mutation reverts one source file of the solution and the tests catch it.
- The five tasks cover five different zod subsystems; `--discover` generalizes the mining.
- Official Harbor jobs need Docker; local replay uses the same `grade.py` and reward rule.
