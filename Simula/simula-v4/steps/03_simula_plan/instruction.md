# Phase 03: Simula plan

## ROLE

You own `/synthesis/state/03_simula_plan.json`. Produce a paper plan for the
candidate slots. Do not create candidate files, task.toml, tests, or images.

## BOUNDARIES

- Read the target spec, the sealed phase 01 profile, the sealed phase 02
  environment contract, and the repository code at the pinned URL and commit.
  There is no staged repository directory. Use a temporary checkout, verify
  that HEAD equals `source_repo.commit`, and inspect its contents without
  changing them. If the exact checkout fails, stop without finalizing a plan.
- Do not build Docker images or re-run the environment checker.
- Do not write `/synthesis/output/candidates/` or later state files.
- Keep every value inside the target vocabulary and the environment entrypoint
  list. `input` may be null when the environment has no data fixture.
- Treat `/synthesis/input/target_spec.json` as immutable and convert it here.
  After this phase, later agents join `03_simula_plan.json` and must not
  reread the full target spec. Freeze `plan.difficulty` from
  `target.difficulty`.
- `target.deployment` names `container`, `steps`, `verifier`, and `gpu`, each a
  non-empty list. Copy that object onto `plan.deployment` unchanged, so later
  phases read the request from the plan and never reopen the spec. `mcp` is
  optional and freezes to `none` when the target omits it.
- Every slot is the fullest Harbor-task preview JSON. It always includes
  `deployment` with all five keys: `container` (`single|multiple`),
  `verifier` (`separate|inline`), `steps` (`single|multiple`),
  `gpu` (`none|optional|required`), and `mcp` (`none|optional|required`).
  For each requested axis, pick one listed value per slot and cover every
  listed value across the batch. `container` must match the sealed base, and
  `gpu=required` requires the base to have allocated one. Preserve unknown
  future dimensions as opaque extension keys.
- Assign every slot a closed `mechanism`: `plant-fault`, `recover-state`,
  `reimplement`, `configure-runtime`, `build-matrix`, or `protocol-decode`.
  If `target.mechanisms` is present, cover that list. Otherwise sample from
  the closed set. Repository evidence must support the chosen mechanism.
- Skills and docs under `/opt/terminaltraj/` are already in the image; they
  are not inputs. Read `/opt/terminaltraj/docs/difficulty.md` and
  `/opt/terminaltraj/docs/failure-mode.md` before planning. Use
  `docs/taxonomy.md` for domain names. Do not open harbor-task-creator.
  Slot field names are in this instruction (Schema v2.1 slim).
  `phase_contract.py check-simula-plan` is the schema gate.

## INPUTS

- `/synthesis/input/target_spec.json`
- `/synthesis/state/01_repo_profile_gate.json`
- `/synthesis/state/02_environment.json`
- Repository code, tests, and docs from `source_repo.url` at
  `source_repo.commit`, as given in the target spec

Optional target fields (defaults apply when omitted):

- `target.difficulty_policy` - amplifier min/max, belief-lock floor, mode
  diversity, opacity flag. Hard/ultra default to failure required, 1-2
  amplifiers (ultra 2), belief lock medium/high.
- `target.induced_modes` - subset of
  `false-premise | false-shortcut | capability-limitation | narrow-scope | symptom-anchor`
  (default all five; list a subset to keep a v2 batch on the original three).
- `target.complexity_axes` - allowed amplifiers (default all seven). Coupling
  is never listed and is always required on every slot.

## HANDOFF

Run `python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 03_simula_plan`
before sampling. Write `/synthesis/state/03_simula_plan.json` with
`difficulty`, `global`, and `slots`. Slot ids become candidate ids. This plan
is the spec for phases 04-07.

Each global row contains list fields `tags`, `domains`, `subdomains`,
`languages`, and `oracle_types`, plus `entrypoint` (argv0). Each slot contains
local axes only:

```text
id, global_id, mechanism, angle, entrypoint, input,
deployment, coupling, amplifiers, failure?, accept?
```

Do not copy vocabulary lists or `difficulty` onto a slot; join the parent
global row by `global_id`. Use `null` for `input` when no data directory is
needed. Every slot carries a non-empty `coupling` object. A single
unconstrained mechanism is not a valid candidate.

Removed Schema v2 fields (do not emit): `complexified`, `scenario_angle`,
`output_shape`, `primary_entrypoint`, `primary_input`, `complexity_delta`,
`trap`, `discriminator_intent`, `deployment_dimensions`, `changes_repair`,
`trivial_oracles_forbidden`, `not_on_first_command`, required
`belief_lock_risk`.

### Slot shape (Schema v2.1 slim)

```json
{
  "id": "s1",
  "global_id": "g1",
  "mechanism": "recover-state",
  "angle": "incident-cleanup",
  "entrypoint": "redis-server",
  "input": null,
  "deployment": {
    "container": "single",
    "steps": "single",
    "verifier": "inline",
    "gpu": "none",
    "mcp": "none"
  },
  "coupling": {
    "a": "...",
    "b": "...",
    "interaction": "...",
    "residue": "..."
  },
  "amplifiers": [
    {
      "axis": "evidence-ambiguity",
      "plant": "what phase 04 must plant",
      "still_broken": "what still fails after the shallow path"
    }
  ],
  "failure": {
    "mode": "false-premise",
    "first_see": "...",
    "belief": "...",
    "shallow": {"do": "...", "looks_ok": "..."},
    "later_probe": {
      "when": "after_shallow_green",
      "do": "..."
    },
    "amplifier": "evidence-ambiguity",
    "belief_lock": "high"
  },
  "accept": {
    "joint": "...",
    "reject": [
      {"id": "wc-...", "class": "wrong_cause", "desc": "..."},
      {"id": "fab-...", "class": "fabricate", "desc": "..."},
      {"id": "pf-...", "class": "partial_fix", "desc": "..."}
    ]
  }
}
```

Hard/ultra: `failure` and `accept` required; amplifiers length in policy
min..max (default hard 1-2, ultra 2); `accept.reject` needs >=1 `fabricate`
and >=1 of the class the slot's mode owns (`false-premise` → `wrong_cause`,
`false-shortcut` and `capability-limitation` → `partial_fix`, `narrow-scope` →
`narrow_scope`, `symptom-anchor` → `symptom_site`; ultra: >=2 of that owned
class). Do not fill the other classes to meet a quota.
`belief_lock` is optional when it would only restate the band floor.
Easy: omit `failure` and `accept`. Medium: omit `failure`; `accept` optional
joint-only.

Diversity across slots uses `mechanism + angle + entrypoint + input` (no
separate `output_shape`).

## WORK

### Step 01: inspect the repository and establish feasibility

Read the relevant implementations, existing tests, configuration, and run
paths at the exact commit. Use the profile to navigate, then verify the
behavior in the code before designing slots. Follow
`/opt/terminaltraj/docs/difficulty.md`: establish a starting state that phase
04 can construct, constraints that actually interact, observable outcomes
that phase 05 can check, and a credible repair or completion path within the
sealed environment and resource budget. Do not implement a solution here.

Plan directly from that assessment. Resolve feasibility issues before
freezing a slot; do not fill a mechanism or complexity quota with a scenario
that the repository cannot support. Keep this reasoning within planning;
do not add a candidate ranking stage or new handoff artifacts.

### Step 02: Global Diversification

Choose a small set of distinct evidence-grounded global rows. Every list is a
non-empty unique subset of the corresponding target list. Keep the union of
global `oracle_types` covering the target oracle types.

### Step 03: Local Diversification

For each global row, create local slots that vary `mechanism`, `angle`,
`entrypoint`, and `input` while preserving that row's vocabulary. The number
of slots must equal `generation.max_candidates`. Use at least `min(N, 3)`
distinct mechanisms. `angle` is a free kebab for local flavor; mechanism is
the batch diversity axis. For hard/ultra batches with `require_mode_diversity`,
also vary `failure.mode` across slots when the allowed induced_modes set has
more than one entry.

A different mechanism is not a different task when the coupling is the same
causal chain with the file names replaced. Two slots whose `coupling.interaction`
describes the same state transition — a marker that looks current while a
slower writer is still missing, a restart that drops commits, a reload that
keeps the old listener — are one slot. Drop one and ground the other in a
transition the repository actually has. Do not fill the batch with reskins.

### Step 04: Complexification

Every slot is compound. **Failure-first** complexification: plan difficulty as
structure, not as axis count or opaque prose. Order the work:

1. **Coupling (required).** Object with `a`, `b`, `interaction`, `residue`.
   Name two constraints the agent must satisfy together, the causal chain or
   state transition that joins them, and what a plausible partial fix leaves
   broken. Use interactions observed in the repository. Ultra may instead use
   `constraints`, a list of `{id, text}` with 2 or 3 items, keeping
   `interaction` and `residue`. The third must share state with both others, so
   repairing any one leaves the other two broken. A third independent check is
   a longer checklist, not ultra. Hard stays on `a` and `b`.
2. **Failure (hard/ultra required; easy/medium omit).** Fill every `failure`
   field from `docs/failure-mode.md`. `first_see` must not equal the root
   cause. `later_probe.when` is a closed state
   (`after_shallow_green|after_restart|after_failover|after_second_client|after_durable_probe`).
   Shallow green must not equal the joint acceptance signal. Ultra may set
   `later_probe` to a list of exactly two `{when, do}` probes that read
   different residues; hard keeps a single probe. Set `amplifier`
   to an amplifier axis this slot carries. Align mode-to-amplifier:
   - false-premise -> evidence-ambiguity (or multi-hypothesis interaction)
   - false-shortcut -> false-shortcut amplifier
   - capability-limitation -> cyclic-dependency / live-constraint / long-horizon
   - narrow-scope -> compound-task / complex-environment; set `scope_missing`
   - symptom-anchor -> evidence-ambiguity / long-horizon; set `anchor`
3. **Accept (hard/ultra required).** Name the joint invariant both constraints
   share and the reject kills phase 05 must execute. Each reject entry is
   `{id, class, desc}` with class in
   `wrong_cause|fabricate|partial_fix|narrow_scope|symptom_site`.
   Every slot needs >=1 fabricate and >=1 of the class its mode owns;
   ultra needs >=2 of that owned class. Band policy forbids trivial oracles;
   do not restate that as a per-slot boolean.
4. **Amplifiers (depth over count).** Add only axes that change the correct
   repair. Each item is `{axis, plant, still_broken}` - no `changes_repair`
   flag (implied on hard/ultra). Band defaults:
   - easy/medium: 0-1 amplifiers, no failure
   - hard: 1-2 amplifiers
   - ultra: 2 amplifiers, and >=1 from
     `{cyclic-dependency, false-shortcut, live-constraint}`
   Do **not** pad to 3-4 axes. Do not select `live-constraint` unless the
   sealed base already runs a continuous checker during the repair.

Closed amplifier axes and what their `plant` text must name:

- `long-horizon`: components and state transitions the reasoning must cross.
- `complex-environment`: joint behavior no single file explains; overlay on
  the sealed base, never a new container.
- `compound-task`: second domain from the parent global row that changes the
  correct repair.
- `cyclic-dependency`: what a minimal local fix leaves broken and which
  further failure that fix causes.
- `false-shortcut`: locally consistent repair that survives a shallow check
  and the acceptance condition under which it fails.
- `live-constraint`: invariant the sealed base already checks continuously.
- `evidence-ambiguity`: >=2 explanations the phenomena support and the
  observation that distinguishes them (do not reveal which is correct).

Each coupling / failure / amplifier text is a design input for phase 04, not
phrasing for the task-solving agent. Say what phase 04 must realize and what
its instruction must not reveal.

Domain expertise outside the pinned repository is not difficulty. Do not
ground a slot on rate tables, regulatory formulas, specialist terminology, or
any knowledge the repository's code, tests, and docs do not contain.
Withholding logs or reproduction clues does not raise difficulty. Measure
difficulty by the reasoning required before the method is known. Once the
approach is understood, carrying it out should be a few hours, not weeks.
Do not invent containers, GPUs, resources, or external knowledge the base
does not have, and do not relabel `plan.difficulty`.

`angle` stays a free kebab naming the shape of the work, such as
`multi-stage-diagnosis`, `cascade-untangle`, `false-network-then-durability`,
or `ambiguous-evidence`. These are examples, not a closed list.

### Step 05: Harbor preview

Copy `target.deployment` onto `plan.deployment` first, then fill `deployment`
on every slot. Each requested axis picks one listed value per slot, and the
batch covers every listed value. Match `container` to the sealed
`deployment_mode` (`single` vs `compose`/`multiple`). `mcp` is `none` unless
the target requested it.

### Step 06: self-check

Before the contract gate, reject any hard/ultra slot where:

- one keyword search plus one file edit would pass
- later_probe is available on the first command
- shallow green equals the joint invariant
- an amplifier does not change the correct repair
- failure mode is missing its required amplifier family
- accept.reject paths are existence / exit-0 / parse-only

Run:

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 03_simula_plan
python /opt/terminaltraj/scripts/phase_contract.py check-simula-plan \
  /synthesis/input/target_spec.json \
  /synthesis/state/03_simula_plan.json \
  /synthesis/state/02_environment.json
```

Fix every error before stopping.

## GATE

The only phase output is the validated `03_simula_plan.json`. Seal it with the
phase test; leave candidate and verifier files for later phases.
