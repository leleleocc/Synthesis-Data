---
name: simula-synthesis
description: Generate Simula candidate instructions, environments, task manifests, and verifiers with phase-scoped progressive disclosure.
---

# Simula synthesis local skill

Read only the reference file needed for the current phase and candidate. Do
not copy the whole skill into a prompt or expose later-phase fields early.

`/synthesis/input/target_spec.json` is the immutable input for phases 01-03.
Phase 03 converts it into `03_simula_plan.json` (`difficulty`, `global`,
`slots`). After that conversion a slot is the fullest Harbor-task preview:
local axes plus all five `deployment`, and for hard/ultra a sealed
`failure` plus `accept`. Phases 04-07 must not reread the full
target spec; they join the sealed plan by slot id.

Optional target fields (`difficulty_policy`, `induced_modes`,
`complexity_axes`) narrow the Schema v2.1 slim difficulty contract; missing fields
freeze to band defaults inside `phase_contract.py`.

The orchestrator should pass a small projection to a subagent: phase 04
receives one slot (including failure fields), its parent global row, plan
difficulty, and the instruction/environment fields it needs; phase 05 receives
that same slot, `accept`, the candidate instruction,
`failure_realization`, and verifier/task fields.

Every slot has a closed `mechanism` (`plant-fault`, `recover-state`,
`reimplement`, `configure-runtime`, `build-matrix`, `protocol-decode`). Phase
03 samples at least `min(N, 3)` distinct mechanisms. Optional
`target.mechanisms` narrows the set and must be covered. Every slot is
compound: every slot carries `coupling` plus 0-2 `amplifiers` (structured
text; depth over axis count). Hard/ultra also plan a primary `failure` and
`accept.reject` kills - not a 3-4 axis quota.

References under this skill combine quality and Harbor file format. Read only
the reference needed for the current phase; `phase_contract.py` checks closed
vocab and on-disk alignment. The remaining Harbor skill references are the
original example and task field reference.

Phase 02 reads `references/environment.md`. Keep the base
generic. Topology follows phase 01 compose evidence, not a later slot
wish. One batch cannot mix single and multiple container bases. Phase 02
may set `resources.gpus = 1` when the target and phase 01 evidence request
GPU. Install once any runtime the whole batch will need. Clone once,
build once, smoke once.

Phase 03 reads the repository code at the pinned URL and commit, assesses
feasibility, then designs slots failure-first: coupling -> failure ->
accept -> amplifiers. Phases 03 and 04 both read
`/opt/terminaltraj/docs/difficulty.md` and `docs/failure-mode.md`; phase 04
includes both in every candidate subagent's context. Slot fields are in the
phase instruction; `phase_contract.py check-simula-plan` is the gate.

Phase 04 reads `references/instruction.md` and `references/environment.md`.
Design from the sealed slot in failure-first order: realize coupling and the failure
timeline in the copied environment, realize amplifiers that change the repair,
write the instruction last (phenomena only), and record `failure_realization` for
hard/ultra. Copy the sealed environment, then plant the mechanism without
naming it. Hard and ultra require load-bearing coupling, a shallow-green path
that is not the pass condition, later_probe, and a joint invariant
phase 05 can check. Opacity is not difficulty. Across a batch, instructions
must not be clones. Follow the shared difficulty bands for disclosure: keep
real logs and reproduction clues, including paths and error strings inside
genuine symptoms, but do not identify a file as the diagnosed defect site in
hard/ultra instructions, supply a root cause or repair recipe, or leak failure
fields. Keep sealed topology on the copy. Do not docker build a candidate
image; `bash -n` is the environment check. Write `04_task_design.json` as
candidates appear.

Phase 05 reads `references/tests.md` and `references/task-toml.md`. The
verifier is an accept-gate: consume `accept` and
`failure_realization`, then Task -> sealed wrong paths -> tests that kill those
paths, and prove it with executed negative cases (`wrong_cause`,
`fabricate`, `partial_fix`). Map `joint` in
`checked_requirements`. Trivial existence/exit-0/parse-only oracles are
invalid for hard/ultra. `tests/test.sh` must not install packages. Bake
`pytest==9.1.1` and `pytest-json-ctrf==0.5.2` into the candidate
`environment/Dockerfile` when inline, or `tests/Dockerfile` when separate.
Customize `task.toml` to the slot (single vs multiple container, single vs
multiple step, inline vs separate verifier, GPU quota, MCP transport). Agent
network is `public`, so HTTP MCP can reach its url. A stdio `command` must
appear in the candidate environment.

Phase 05 owns `task.toml`; phase 06 assembles it and must install Harbor
to run `Task.is_valid_dir()` plus `TaskConfig.model_validate_toml()`, then
`harbor run -a nop` and `harbor run -a oracle` on every package (GPU: `-e daytona`).
Nop reward 0 and oracle reward 1 are the passes. An oracle failure is repaired
in the packaged `solution/solve.sh`, using the sealed slot and
`failure_realization`, or in the assembled environment, then both trials are
rerun. Phase 06 does not edit the instruction or tests to make oracle pass.
Phase 07 re-runs those library checks, then
must spawn two read-only reviewers per candidate: a static reviewer for
`/opt/terminaltraj/docs/static-checks.md`, and an implementation reviewer
for `/opt/terminaltraj/docs/task-implementation.toml` plus taxonomy and
`difficulty.md` context. Their initial reviews run in parallel when capacity
allows, against the same unchanged package. Pass the actual package and
relevant review docs,
without earlier design reasoning or self-assessments. Each returns
per-item `name`, `outcome` (`pass`, `fail`, or `not_applicable`), `path`, and
`reason`; retain the reports in `review_reports.static` and
`review_reports.implementation`. Process a bounded number of candidates at
once.

Only the phase 07 main agent merges findings, edits files, reruns nop and
oracle, writes review state, and decides publication. After
repairs, the affected reviewer re-reviews the current files; use both if
both scopes changed or the impact is uncertain. Keep the package unchanged
while reviewers inspect it. `difficult` and `essential_difficulty` are
advisory: perceived ease, band mismatch, or difficulty-source preferences
must not cause rejection, repair, difficulty relabeling, or
`rubric_ok=false`. Keep their honest outcomes with `advisory: true`, not
`not_applicable` merely to bypass a disagreement. Other criteria must
identify independent correctness, fairness, alignment, resource, or
task-validity defects to block publication. Difficulty enforcement lives in
phases 03/04/05 (failure contract + negative cases), not at publish.

Skip Agent Trials, Cheat, Fortify, AI-detection, and Docker Build. After any
packaged edit, re-run nop and oracle. GPU trials need
`DAYTONA_API_KEY` from the factory environment. The main agent repairs a
failing blocking check in the packaged task with the smallest change that
makes it pass: environment, tests, or `solution/solve.sh`; edit instruction.md
only for heading, absolute-path, or suffix failures. After every repair, re-run
nop and oracle and repeat until nop returns 0 and oracle returns 1. Do not
bounce the candidate to phase 05.
Do not fetch TASK_REVIEW_AUTOMATION.md.
