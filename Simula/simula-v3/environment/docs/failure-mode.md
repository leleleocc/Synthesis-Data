# Failure modes for task design

Phase 03 uses this document when filling `failure` and choosing amplifiers.
Phase 04 reads it before designing a candidate and pastes it, in full, into
every candidate subagent's assignment. It says which agent failures a task is
allowed to cause, and how those failures map onto Schema v2.1 slim fields. It
does not change `plan.difficulty` and it does not invent axes outside the
sealed `coupling` + `amplifiers`.

The modes come from Zhao et al., *Failure as a Process: An Anatomy of CLI
Coding Agent Trajectories* (arXiv:2607.09510). On Terminal-Bench, 1,184 failed
trajectories, the decisive error lands at a median of step 7, while the
trajectory runs to a median of 27. The first visible sign of failure comes
about 10 steps after that error. The opening situation and the starting
environment fix the agent's belief before a verifier ever runs.

## Induced modes (hard / ultra only)

These are failures of belief or execution while the needed information is
already in the environment. A hard or ultra slot picks exactly one as
`failure.mode`. An easy or medium slot must omit `failure`.

| Mode | Trajectory shape | Fill `failure` like this | Prefer amplifier |
| --- | --- | --- | --- |
| **false-premise** | Agent locks onto an unverified assumption about the task or environment | `first_see` looks like a common wrong cause; `belief` names that cause; distinguishing probe is late | `evidence-ambiguity` (or coupling.interaction that names competing explanations) |
| **false-shortcut** | Local repair is consistent, survives a shallow check, leaves a coupled constraint broken | `shallow` goes green on the wrong repair; `later_probe.do` fails only after that green | `false-shortcut` |
| **capability-limitation** | Strategy is reasonable; execution still fails because of an in-repo interaction | `belief` may be a partial strategy; residue is an interaction the repo actually has | `cyclic-dependency`, `live-constraint`, or `long-horizon` |
| **narrow-scope** | The visible locus is a real defect and its repair is real; another in-repo locus the joint outcome needs was never treated as in scope | `belief` names the visible part; `scope_missing` names the unopened locus; the later probe reads that locus's contribution | `compound-task` or `complex-environment` |
| **symptom-anchor** | The first emitted evidence nominates one place to edit; editing it removes the symptom; the cause is upstream and no second competing cause is required | `belief` and `anchor` name that tempting place, which is not the cause; the cause stays out of `first_see` | `evidence-ambiguity` or `long-horizon` |

### Field checklist for `failure`

```text
mode           in induced_modes (default: all five)
scope_missing  narrow-scope only; the in-repo locus a visible-part repair never touches
anchor         symptom-anchor only; the emitted evidence's edit site, which is not the cause
first_see      concrete phenomenon at boot / first inspect; NOT the root cause
belief         executable wrong premise or strategy the observation invites
shallow.do     what the locked agent does
shallow.looks_ok  the local signal that looks like success
later_probe      one {when, do}; ultra may use a list of exactly two
later_probe.when  closed enum: after_shallow_green | after_restart |
                  after_failover | after_second_client | after_durable_probe
later_probe.do distinguishing observation; != first_see; != looks_ok;
                  two probes must read different residues
amplifier      an amplifier axis present on this slot
belief_lock    optional; omit when equal to the band floor
```

Hard cut rules the contract also enforces:

- Later probe must not sit on the first command output. Placing it there
  lets the agent recover immediately - that is the easy version of the task.
- Shallow green is not the joint acceptance signal. If `looks_ok` equals
  the verifier's pass condition, the failure is hollow.
- `amplifier` must appear in `amplifiers[].axis`.
- Mode-to-amplifier alignment follows the table above.

### Modes you may mention only as secondary texture

- **Output misreading** and **ignored signal**: use only when the real signal
  is genuinely easy to misread. Do not plant a misleading string that has one
  intended reading. Prefer folding these into false-premise with
  evidence-ambiguity rather than inventing a fourth induced mode.

## Forbidden modes (every band)

These failures blame the task. A candidate that depends on one of them goes
back to the subagent. Knowledge-gap is always forbidden by policy default.

- **Environment blocker.** The correct repair cannot be carried out because a
  file, permission, service, or dependency is missing or unreachable. The
  correct path must be completable inside the sealed environment.
- **Knowledge gap.** The agent lacks domain, tool, or API knowledge that the
  pinned repository does not contain. A stronger model skips this, so it is
  not difficulty. Do not raise the band by hiding a command, a formula, or a
  term that the repo's code, tests, and docs do not teach.
- **Specification neglect.** The agent ignores or forgets a requirement the
  instruction stated. Every extra untested sentence raises this. State only
  the broken outcome and the end state the verifier checks. A requirement the
  verifier does not enforce is a defect, not difficulty.
- **Premature action.** The agent acts before it can verify anything. Give the
  starting state something that can be observed. Do not make the first step a
  blind edit.
- **Instruction-named anchor.** For `symptom-anchor`, the tempting site must be
  evidence the environment emits. A sentence in the instruction that names the
  crash file is a leak, the same as naming the cause.

## Accept and verifier

82% of failed trajectories keep running after the error is past recovery, and
26% fabricate a successful result, usually at the moment recovery becomes
impossible. Repairing the wrong cause consumes 39% of wasted steps.

Phase 03 writes `accept` for hard/ultra:

- `joint` - holds only after the real repair; involves both coupled
  constraints (string, or `{statement, checks>=2}`).
- `reject[]` - list of `{id, class, desc}` with class in
  `wrong_cause | fabricate | partial_fix | narrow_scope | symptom_site`.
  Every hard/ultra slot needs >=1 `fabricate` and >=1 of the class its mode
  owns (`false-premise` → `wrong_cause`, `false-shortcut` and
  `capability-limitation` → `partial_fix`, `narrow-scope` → `narrow_scope`,
  `symptom-anchor` → `symptom_site`). Ultra needs >=2 of that owned class.
  Do not fill the other classes to meet a quota.

Phase 05 must execute disposable negative cases for every reject id, record
them under `negative_cases` as a **list** of
`{id, class, must_fail, executed}`, and map `joint` in `checked_requirements`.

A file that exists, a command that exits zero, or a format that parses is not
enough: a locked agent will produce exactly that. The fabricated artifact and
the artifact from repairing the wrong cause must both fail.

## Axis map (structure vs trajectory)

| Induced failure | Prefer amplifier | Minimum env structure |
| --- | --- | --- |
| false-premise | evidence-ambiguity, coupling | first symptom resembles another common cause; distinguishing probe is late |
| false-shortcut | false-shortcut, coupling | wrong repair goes shallow-green; deep probe fails |
| capability-limitation | cyclic-dependency, live-constraint, long-horizon | reasonable strategy still hard because of in-repo interaction |
| narrow-scope | compound-task, complex-environment | visible repair is real; the missing locus changes the correct repair |
| symptom-anchor | evidence-ambiguity, long-horizon | first emitted evidence names a site that is not the cause |
| forbidden: knowledge-gap | - | fact not taught by pinned repo |
| forbidden: specification-neglect | - | instruction sentence verifier will not check |
| forbidden: environment-blocker | - | correct repair unreachable |
| forbidden: premature-action | - | no observable starting state |

`false-shortcut` appears both as amplifier axis and induced mode on purpose:

- **axis** = structural pattern in the environment
- **mode** = trajectory-level failure morphology
