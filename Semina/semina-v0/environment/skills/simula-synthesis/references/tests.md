# Candidate tests/

This file defines phase 05 verifier design and the Harbor test-tree shape.
`phase_contract.py` checks fixtures, fail
reasons, and form diversity; it does not invent the oracle.

The verifier is an accept-gate, not a test collection. The goal is not
"generate N tests". The goal is: can this distinguish a correct
implementation from an incorrect one.

## Design

Do not go Task -> Tests. Go Task -> likely errors -> tests that kill those
errors.

For hard/ultra, start from the sealed slot fields - do not invent a parallel
error list:

1. `accept.joint` (both coupled constraints).
2. `accept.reject` entries with `class=wrong_cause` - each id becomes a
   disposable wrong case that must fail.
3. `accept.reject` entries with `class=fabricate` - marker files, stubbed
   status, fake reports, hardcoded green output.
4. `accept.reject` entries with `class=partial_fix` - satisfy constraint A
   only, process-up only, advertised continuity without durability, etc.
5. `failure` / `failure_realization.shallow_path` - the locked agent's local
   repair is a wrong-cause or partial-fix case, never the pass condition.
6. Typical residual modes when the intent underspecifies them: off-by-one,
   boundary values, malformed input, missing output, copied input, state
   inconsistency.

Under hard/ultra band policy, existence-only checks, exit-0-only checks, and
parse-only checks are invalid as the joint oracle. Two assertions that kill
wrong implementations are worth more than twenty happy-path checks. Do not
pad coverage.

## Calibrate with correct and wrong cases

After writing the accept-gate, execute the actual `tests/test.sh` in
disposable, isolated copies of the candidate runtime against:

- a temporarily constructed correct output, state, or implementation,
  appropriate to the task (must pass)
- every sealed hard/ultra reject id (`wrong_cause`, `fabricate`,
  `partial_fix`) (must fail)
- plus missing output, empty output, wrong values, copies of input, hardcoded
  stubs, and other negative-space violations where the instruction makes them
  relevant (must fail)

Record hard/ultra runs under the verifier handoff as a **list** joined to
`accept.reject`:

```json
"negative_cases": [
  {"id": "<reject-id>", "class": "wrong_cause", "must_fail": true, "executed": true},
  {"id": "<reject-id>", "class": "fabricate", "must_fail": true, "executed": true},
  {"id": "<reject-id>", "class": "partial_fix", "must_fail": true, "executed": true}
]
```

Join `id` and `class` to sealed `accept.reject` entries. `executed: true` is
allowed only after a real disposable run. Map `joint` inside
`checked_requirements`. Object-by-class form was removed.

Phase 05 writes the Harbor reference solution at `solution/solve.sh` from the
sealed slot, in a writer that never sees `instruction.md` or `tests/`. The
positive calibration case is that script. Do not write the verifier against it,
and do not rewrite it against the verifier; a mismatch goes back to the writer
that owns it, with only the observed failure. For behavior and state tasks, the
correct case must exercise the real system or recovered state; do not fabricate a
reward or mock verifier checks. Reset the runtime between cases and use the
same verifier for correct and wrong cases. After any verifier change, rerun
both kinds of case.

For native steps, execute the declared sequence with each step's selected
verifier, preserving prior-stage state within a case. Reset the runtime
between cases. Include plausible shortcuts identified during review, plus
valid alternate formatting, unspecified ordering, harmless extra fields,
and stated tolerances where the instruction permits them.

Keep temporary repairs, solved outputs, and runtime state out of the
candidate's initial environment and package. Retain only fixtures, goldens,
and helpers genuinely needed by the verifier under `tests/`.

If a wrong case passes, the verifier is too-loose. If a reasonable correct
case fails, it is too-strict. If the shallow green path from
`failure_realization` passes the joint check, the oracle is wrong - it is
checking the local signal, not the joint invariant. This is more useful than
test counts.

## Output

Harbor still needs a binary reward: write `1` or `0` to
`/logs/verifier/reward.txt` on every exit path, only after the real checks
complete. That bit is the gate.

Do not stop at the bit. Print a per-check line so later review can score
quality instead of discarding the whole run:

```
normal case: pass
edge case: fail
error handling: fail
state check: pass
joint: pass
wrong_cause:replicaof-only: fail
```

Every failure path must also print a reason. A silent `fail()` counter is
invalid.

## Mechanics

`tests/test.sh` is the shared Harbor entry; native steps may override it with
`steps/<name>/tests/test.sh`; apply the following to each selected tests tree.
Each selected entry must not install packages
(`pip`, `uvx --with`, `apt-get`, `curl | sh`). Canonical pins:
`pytest==9.1.1` and `pytest-json-ctrf==0.5.2`. Inline: bake them into the
candidate `environment/Dockerfile`. Separate: bake them into
`tests/Dockerfile`. Then invoke bash, python, pytest, or another language.
Compute expected values from pristine fixtures or a fixed reference, never
from files the agent can edit. Existence-only checks are not enough.
Behavior and state oracles must probe the running system or recovered
state. Ship every `goldens/`, `fixtures/`, and helper under `tests/`.
Do not copy tests or solutions into the agent image. Inline pinned pytest
is a runtime dependency, not an answer leak.

Inline only: after the agent finishes, Harbor uploads that tests tree to
`/tests/` and runs its executable `test.sh`. Do not describe that upload as
the separate-verifier path.

## Separate verifier

https://docs.harborframework.com/tasks/separate-verifier

`environment_mode = "separate"` plus `tests/Dockerfile` starts a new
container. Harbor does not upload `tests/` into it and does not inherit the
agent filesystem. `/tests/test.sh` must already be in the image.

```text
tests/Dockerfile
tests/test.sh
tests/<assertions>     # pytest file, or the checks inlined in test.sh
tests/fixtures/        # only if the grader reads them
tests/goldens/         # only if the grader reads them
```

```dockerfile
FROM python:3.12-slim
RUN pip install --no-cache-dir pytest==9.1.1 pytest-json-ctrf==0.5.2
WORKDIR /tests
COPY . /tests
RUN chmod +x /tests/test.sh && mkdir -p /logs/verifier /app
```

`COPY` must include `test.sh` and every file it executes. `mkdir -p` covers
`/logs/verifier` and the parent of every artifact path. Grader-only data
stays in this image. Do not COPY this tree from `environment/Dockerfile`.

Harbor copies `/logs/artifacts/` and declared `artifacts` back to their
original source paths. `destination` is the host save path only.
`/logs/agent/` and `/logs/verifier/` are not copied unless listed. An
undeclared agent path is absent. Do not list `tests/` or `solution/` as
artifacts. Declare artifact paths in `task-toml.md`, not here.

Across a batch of two or more candidates, use at least two languages or
preview forms. Follow the oracle, not one template.
