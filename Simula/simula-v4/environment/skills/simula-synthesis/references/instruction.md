# Candidate instruction.md

This file defines both the quality and Harbor file shape for phase 04. The
instruction is the only thing the task-solving agent sees and must be
self-contained.

Design from the sealed slot fields. The agent never sees the labels.

- `mechanism` and `angle` shape the opening situation.
- parent `oracle_types` shape the acceptance evidence.
- `coupling` (`a`,`b`,`interaction`,`residue`) and `amplifiers`
  (`{axis,plant,still_broken}`) are design inputs for the environment.
  Read the amplifier `axis` to know which kind of difficulty it is. Do not
  copy the causal link into the instruction.
- `failure` (hard/ultra) is a design input for the environment timeline, never
  wording for the instruction. Do not name the mode, false belief, shallow
  green path, or distinguishing probe.
- `entrypoint` / `input` are absolute paths for the environment
  and the verifier. They are not a list to copy into the instruction.
- `plan.difficulty` is the work band, not silence.

The instruction describes phenomena, not the specific problem. The agent
inherits a situation they can observe. They do not inherit a diagnosis, a map
of the environment, a failure label, or a procedure.

Be concise. Say what is broken and what end state must hold, and nothing
more. Do not add a preamble, a heading, a role, background the agent can
read in the repo, or a sentence that restates another sentence. If a
sentence does not change what the verifier checks, delete it.

**Opacity is not difficulty.** A shorter instruction, withheld path, or
missing log does not raise the band. Hardness lives in the environment's
coupling and failure timeline, which the instruction must not narrate.

## Write

- The current situation as what is happening: a service that will not stay
  up, a replica that lags, a file that is missing, an invariant that no
  longer holds. Name the starting state, not the cause.
- Acceptance criteria as the healthy end state a verifier can observe:
  processes, ports, invariants, and artifacts. Name an output path only when
  the agent must create that artifact and no running system already determines
  where it lands. State the outcome, not the cause that produces it.
- The shallow path must still look plausible after the instruction is read.
  A sentence that names the dropped record, the slow source, the clock that
  already looks caught up, or the component to change has turned the
  acceptance criterion into a repair. Delete it. The later probe checks that
  case; the instruction does not.
- A do-not-modify constraint only when violating it would still satisfy the
  end state. State the protected artifact, not the surrounding layout.

A verifier must turn every acceptance criterion into an assertion. Vague
goals, unbounded network work, and requirements with no observable output
are invalid.

## Layout

- `deployment.steps=single`: write the candidate's root `instruction.md`.
- `deployment.steps=multiple`: write at least two `steps/<name>/instruction.md`
  files and record their execution order in the design record's `steps`
  list. Names are unique directory components. A root instruction is not
  required. Each stage states its observable inputs, outputs, and acceptance
  conditions in the shared runtime; the sequence covers both coupled
  constraints. Phase 05 consumes these files and their order.

Each instruction must be self-contained for its stage. Apply the same
disclosure and format rules to root and step instructions.

## Do not disclose

- A planted fault, root cause, or confirmed internal diagnosis. Follow the
  difficulty band's rules for identifying the affected area; hard/ultra
  instructions must not name a diagnosed defect site.
- A cause inside an acceptance criterion. "The result must include the late
  records the slow source wrote after the clock looked caught up" names the
  repair. "The result must agree with the full history" does not.
- Possible solutions, approaches, algorithms, or repair recipes.
- Trap machinery: induced mode names, false beliefs, "do not just restart",
  "the network is fine", which observation distinguishes explanations, or
  which shallow check looks green.
- Planning fields: do not quote or paraphrase `coupling`, `amplifiers`, `failure`,
  `accept`, or `failure_realization` text.
- Anything the agent can learn by inspecting the environment: config paths,
  socket paths, helper scripts, binary paths, flags, ports, file layouts,
  fixture schemas, internal APIs, and which command to run. The agent has a
  shell. Discovery is part of the task, not preamble to delete.
- A tour of the tree, a walkthrough of how to succeed, or a checklist that
  restates the verifier.

Real symptom logs and the observable failure are allowed at every band. Quote
only the symptom the agent cannot see without already having solved the task,
such as a wrong value, a missing record, or a broken invariant. Do not paste a
failing command, a reproduction recipe, or the path of the evidence. A path or
error string that appears inside a genuine quoted log is a clue, not a license
to name the file that holds it or the command that produced it. Do not annotate
evidence with the known cause or a repair recipe.

## Difficulty

`docs/difficulty.md`, the shared definition used by phases 03 and 04, is
already in this assignment in full. Apply `plan.difficulty` to the reasoning
and interacting constraints realized in the candidate. Do not re-read or
truncate it, and do not substitute a rule about hiding clues or adding
outputs for the shared difficulty bands.

For `hard` and `ultra`, realize exactly the amplifiers present in this slot and no others. A slot carries coupling plus 1-2 amplifiers
(ultra: 2, including a feedback-class axis), chosen in phase 03  -  not a 3-4
axis quota. Only realize difficulty the pinned repository and the sealed base
environment can actually support. Difficulty is the reasoning required before
the method is known. Once the approach is understood, carrying it out should
be a few hours. Do not raise difficulty by enlarging the environment,
lengthening the exploration, adding repetitive edits, or deleting clues until
the instruction is cryptic.

The sealed `coupling`, `amplifiers`, and `failure` are design
inputs. They tell you what to realize in the environment and what the
instruction must make observable. They are not phrasing to copy. Do not quote
them, paraphrase them, or carry over wording about which repair fails, which
shortcut is tempting, which explanation is wrong, or which observation
distinguishes them. The instruction shows phenomena only. The task-solving
agent must not be able to tell, from the instruction, what the delta or trap
text says.

- `coupling`: both constraints hold together as phenomena, not as a second
  output file. The partial-fix residue stays in the environment.
- `long-horizon`: the reasoning crosses the existing components and state
  transitions the item names. Do not collapse it into one localized edit, and
  do not stretch it by adding edits.
- `complex-environment`: the starting state is understandable only by exploring
  the sealed base, because the relevant behavior is spread across components
  whose joint behavior no single file explains. Complexity is an overlay on
  that base, not a new container, service, GPU, or resource. A large tree is
  not a complex environment.
- `compound-task`: the task stays focused on one domain from the parent global
  row, and the second constraint pulls in other domains that row covers. The
  second domain must change the correct repair, not merely appear alongside it.
- `cyclic-dependency`: show the observable chain. State the initial phenomenon,
  then the phenomenon that remains after a minimal fix still fails, with both
  constraints holding together. Do not say which fix causes it.
- `false-shortcut`: the environment must make the shortcut the item names
  locally consistent, so it looks right and survives a shallow check, and the
  acceptance criteria must be what exposes it. Do not name the shortcut and do
  not warn the agent away from it. Restarting, reverting, or trusting the first
  measurement should be tempting without the instruction saying so.
- `live-constraint`: the invariant the item names must be checkable throughout
  the repair, not only before and after it. State it as an operating condition
  that holds the whole time. Do not say that no safe window exists; the
  condition itself makes that true.
- `evidence-ambiguity`: present phenomena that support every explanation the
  item names, and do not say which is correct or which observation distinguishes
  them. The acceptance criteria must require the outcome that only that
  observation can confirm.

Do not ground difficulty on domain expertise that lives outside the pinned
repository: rate tables, regulatory formulas, specialist terminology, or any
knowledge the repository's code, tests, and docs do not contain.

Do not name a defect file, a planted fault, or a prescribed repair. Two
independent hard edits, or a long checklist, do not meet these bands. If one
keyword search plus one file edit would pass the verifier, the environment is
not done  -  deepen the failure, do not shorten the instruction.

## Diversity

Across a batch of two or more, do not clone one instruction and swap paths.
Vary the opening situation with the slot mechanism and failure mode, and vary the
acceptance-criteria shape. A reader must tell two instructions apart
without looking at paths.

## Shape

- Use an absolute path only for an artifact the agent must create, or for an
  input that is not present in the environment until the agent produces it.
  Do not use a relative path. Do not use a path for a file, socket, config, or
  binary the environment already contains.
- When the agent must write a file, state the exact output format. Do not
  restate a schema the agent can read from a fixture, a sample, or the source.
- Do not use Markdown headings (`#`, `===`, `---`) outside fenced code,
  or evaluation mechanics such as "Submit your answer".
- Do not mention `tests/`, `solution/`, `test.sh`, `solve.sh`, or `reward.txt`.
- End with the Terminal-Bench suffix as its own last paragraph, followed by
  one newline. `N` is 7200 for a single-step task and 1800 for each step of
  a multiple-step task:

```text
You have N seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.
```
