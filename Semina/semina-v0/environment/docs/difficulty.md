# Task difficulty

This is the shared difficulty definition for phases 03 and 04. Read it before
planning or designing a candidate. Phase 04 must include this document in each
candidate subagent's context together with `plan.difficulty`.

Phase 07 uses this definition for advisory feedback only. It does not reject
a task for being too easy, requiring less expertise or time than expected, or
missing an exact difficulty band. Difficulty observations must not trigger
added complexity or relabeling there. Actual verifier and instruction
alignment failures still require repair under their own review criteria.

Difficulty is the reasoning needed to understand the system and achieve the
required outcome while preserving its relevant invariants. A task can expose
real logs, failing commands, reproduction conditions, and symptoms at every
difficulty level. Those clues do not supply the diagnosis or the repair.

An obscure fact, withheld evidence, a larger repository, more output files,
longer builds, more repetitive edits, or a shorter instruction does not by
itself make a task hard. **Opacity is not difficulty.** Keep the existing
difficulty enum, time estimates, and resource limits.

## Sources of difficulty

Choose interactions that the pinned repository can actually exhibit; these
are design options, not a checklist every candidate must satisfy.

- Causal chains: an upstream state or assumption causes a downstream symptom;
  fixing only the symptom leaves the cause active or moves the failure.
- Competing constraints: correctness must coexist with compatibility,
  performance, durability, or a bounded resource budget. A locally reasonable
  change can violate another required property.
- Component boundaries: interfaces, configuration, data representations,
  ownership, or lifecycles disagree across components. Understanding each
  component separately is insufficient to explain the joint behavior.
- Time and state: retries, concurrency, restart, recovery, or failover expose
  failures absent from the normal path. The repair must preserve an invariant
  across the relevant transitions.
- Causal diagnosis: available evidence admits multiple plausible explanations.
  The agent must distinguish the initiating fault from secondary failures and
  choose observations that resolve the ambiguity.
- Belief lock: the opening environment makes a wrong premise, a shortcut, a
  narrow scope, or a symptom site look locally correct long enough that a
  shallow green path exists before the distinguishing probe. `narrow-scope`
  and `symptom-anchor` are belief shapes, not new sources of difficulty.

## Difficulty bands

- `easy`: a localized cause and a short reasoning chain. Both constraints
  remain observable; one can be a straightforward bound on the main repair.
  The instruction may identify the affected file. No `failure` object.
- `medium`: diagnosis within a subsystem requires reading code or docs and
  handling a meaningful interaction or edge transition. The instruction may
  identify the subsystem; the agent determines the cause and exact change.
  No `failure` object; joint on `accept` is recommended.
- `hard`: the agent reconstructs a causal chain, reasons across a component
  boundary, or resolves a substantive constraint conflict. Both coupled
  constraints are load-bearing. The slot carries **coupling + 1-2 amplifiers**
  (not a 3-4 axis quota), a required `failure` with belief lock at least
  medium (omit `belief_lock` when it only restates the floor), and a required
  `accept` that names joint plus reject kills
  (`wrong_cause` / `fabricate` / `partial_fix`). The instruction states the
  broken outcome only. The agent finds the evidence, the reproduction, and the
  repair locus in the environment, then validates the joint outcome.
- `ultra`: interacting hard parts share state. A naive fix to one changes the
  conditions of the other. Same failure and accept requirements as hard,
  with belief lock high, two amplifiers, and at least one feedback-class
  amplifier (`cyclic-dependency`, `false-shortcut`, or `live-constraint`).
  Coupling may carry a third constraint, and `later_probe` may carry a second
  probe; both are optional and both must read shared state, not a longer
  checklist. Two independent hard edits do not meet this band.

## Band reject tests (phase 03 plan / phase 04 design)

Fail the slot or candidate when any of these hold for the stated band:

| Reject if... | easy/medium | hard | ultra |
| --- | --- | --- | --- |
| Coupling missing or one constraint is cosmetic | yes | yes | yes |
| Failure present | reject (must omit) | required | required |
| Later probe available on the first command | n/a | reject | reject |
| Shallow green path equals the joint acceptance signal | n/a | reject | reject |
| One keyword search + one file edit would pass | prefer reject | reject | reject |
| Amplifiers do not change the correct repair | n/a when present | reject | reject |
| Feedback-class amplifier missing | n/a | n/a | reject |
| Instruction names failure mode, false belief, or distinguishing probe | reject | reject | reject |
| Difficulty comes from opacity, tree size, or external knowledge | reject | reject | reject |
| Joint invariant is existence / exit-0 / parse-only | n/a | reject | reject |

## Phase 03: establish feasibility, then plan the failure

Inspect the relevant code, tests, configuration, and run paths at the pinned
commit before committing to a slot. Establish a realizable starting state,
the source-supported interaction, observable success conditions, and a
credible way to satisfy them within the sealed environment and task budget.

For hard and ultra, plan in this **failure-first** order:

1. **Coupling** - `a`, `b`, `interaction`, `residue`.
2. **Failure** - induced mode, first_see, belief, shallow green path,
   later_probe (closed `when` enum).
3. **Accept** - joint invariant and the reject[] kills phase 05 must run.
4. **Amplifiers** - only axes that change the correct repair; depth over count.
   Items are `{axis, plant, still_broken}`.

Do not fill a 3-4 axis quota with thin citations. Keep the stated band in
`plan.difficulty`. Example of a real interaction: "recover replica service
while keeping its durable offset consistent across restart; reconnecting alone
can advertise lost writes." Example of a non-interaction: "repair replication
and write a report."

## Phase 04: realize the planned difficulty

Implement coupling and the failure timeline in the candidate environment
before writing the instruction. Record `failure_realization` for hard/ultra.
Confirm that the coupled behavior and the shallow-green-then-later-probe path
are present in the environment, not in the instruction.

The instruction is two parts. The phenomenon is what is broken now, not why.
The acceptance criterion is the healthy end state a verifier can check. It
names the observable outcome, not the cause, not the repair, and not which
shallow fix looks green. A sentence that already rules out the shallow path
is a diagnosis, not an acceptance criterion. Coupling's causal link stays in
the environment for the later probe.

State the broken outcome. Do not include a command, a path, or a reproduction
procedure the agent can discover in the environment. A quoted log is allowed
only for a symptom that stays invisible until the task is solved; a path or
error string inside that log is not a reason to name the file or the command.
For hard and ultra, do not identify a file as the known defect site, reveal a
planted fault, prescribe a repair, or leak the failure mode / belief /
distinguishing probe. The task is actionable because the environment exhibits
the failure, not because the instruction maps it.
