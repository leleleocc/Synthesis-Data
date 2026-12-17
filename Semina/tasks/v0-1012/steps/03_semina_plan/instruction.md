# Phase 03: Semina plan

## ROLE

You own `/synthesis/state/03_semina_plan.json`. Add the difficulty contract to
each selected meta-task. Do not create candidate files, task.toml, tests, or
images. Do not change the scenario phase 02 already fixed.

## BOUNDARIES

- Read the target spec, the sealed phase 01 condensation, and the sealed phase
  02 meta-tasks. Do not open `/synthesis/input/seed/`. If that directory still
  exists, stop.
- Do not read seed files, seed instructions, or seed tests. The condensation
  has no defect location, so a slot cannot transplant the seed's bug.
- Do not build Docker images. There is no shared base environment.
- Do not write `/synthesis/output/candidates/` or later state files.
- Treat `/synthesis/input/target_spec.json` as immutable and convert it here.
  After this phase, later agents join `03_semina_plan.json` and must not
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
  listed value across the batch. The target wins over the meta-task. When
  `target.deployment.container` lists one value, every slot uses it, and a
  meta-task whose `deployment` differs is rebuilt to that value rather than
  rejected. When it lists both, `container` follows the meta-task. Preserve
  unknown future dimensions as opaque extension keys.
- Assign every slot a closed `mechanism`: `plant-fault`, `recover-state`,
  `reimplement`, `configure-runtime`, `build-matrix`, or `protocol-decode`.
  If `target.mechanisms` is present, cover that list. Otherwise sample from
  the closed set. The target wins: a meta-task that cannot host a requested
  mechanism is not dropped and not replaced. Phase 04 rebuilds its base so it
  can host it.
- Skills and docs under `/opt/terminaltraj/` are already in the image; they
  are not inputs. Read `/opt/terminaltraj/docs/difficulty.md` and
  `/opt/terminaltraj/docs/failure-mode.md` before planning. Use
  `docs/taxonomy.md` for domain names. Do not open harbor-task-creator.
  Slot field names are in this instruction (Schema v2.1 slim).
  `phase_contract.py check-semina-plan` is the schema gate.

## INPUTS

- `/synthesis/input/target_spec.json`
- `/synthesis/state/01_seed_gate.json`
- `/synthesis/state/02_meta_brainstorm.json`

Optional target fields (defaults apply when omitted):

- `target.difficulty_policy` - amplifier min/max, belief-lock floor, mode
  diversity, opacity flag. Hard/ultra default to failure required, 1-2
  amplifiers (ultra 2), belief lock medium/high.
- `target.induced_modes` - subset of
  `false-premise | false-shortcut | capability-limitation | narrow-scope | symptom-anchor`
  (default all five; list a subset to keep a v2 batch on the original three).
- `target.complexity_axes` - allowed amplifiers (default all seven). Coupling
  is never listed and is always required on every slot.

`01_seed_gate.environment_contract` supplies resource and network limits.
`02_meta_brainstorm.selected` supplies one scenario per slot. Do not invent a
scenario this phase.

## HANDOFF

Run `python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 03_semina_plan`
before sampling. Write `/synthesis/state/03_semina_plan.json` with
`difficulty`, `global`, and `slots`. Slot ids become candidate ids. This plan
is the spec for phases 04-07.

Each global row is one selected meta-task, so `plan.global` has one row per
`selected` entry, in selected order. This is not the repo-side node-set split:
there is no shared repository to fan several slots out of, and a row count of
`N // 2` drops sealed scenarios. Each row contains `meta_id`, list fields
`tags`, `domains`, `subdomains`, `languages`, and `oracle_types`, plus
`entrypoint` (argv0), `scenario`, and a `base` object. Each slot contains local
axes only:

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
  "entrypoint": "nats-server",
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

### Step 01: base design, then one slot per meta-task

There is no repository to modify, so the plan has to design each task from
nothing. Do that in two passes, and keep both in the handoff.

**Base design, one per selected meta-task.** Write the global row first and
make it the task's foundation, not a vocabulary label. Copy `scenario` and
`entrypoint` from the meta-task in selected order. Do not rewrite a scenario
that survived the reskin check below. Then write the foundation as a `base`
object on that row, with these keys and no others:

- `stack`: the runtime the scenario needs, taken from the meta-task, as a list
- `start_state`: the state the entrypoint must already hold when the agent starts
- `outcome`: the observable result phase 05 can check, and where that evidence
  comes from
- `envelope`: the resource and network limits this base must fit, copied from
  `01_seed_gate.environment_contract`

A base whose `start_state` phase 04 cannot build inside `envelope`, or whose
`outcome` phase 05 cannot observe, is not done. A kept row's `scenario` and
`entrypoint` stay copies of the meta-task. A row re-based below carries the
new scenario instead, and `base.start_state` names the meta-task it replaced.
`base` is where the foundation lives, and phase 04 reads it rather than
inferring one from the scenario sentence.

**Slot design, one per base.** Bind exactly one slot to each global row, in the
same order. The slot is the variation on that foundation: `mechanism`, `angle`,
`input`, `deployment`, and the whole difficulty contract. Slots must not drift
into a scenario the base does not host. The target wins on a conflict: when a
meta-task cannot host a requested mechanism or a requested `container` value,
rewrite that row's `base` so it can, and say in `base.start_state` what phase
04 has to build instead. Do not drop the request, and do not drop the
scenario's hardness to make room for it. This phase records the rebuild; phase
04 performs it.

Follow `/opt/terminaltraj/docs/difficulty.md`: the starting state must be
constructible inside `environment_contract`, the constraints must interact,
the outcome must be checkable, and the repair must finish within the resource
budget. Do not implement a solution here.

### Step 02: Global Diversification

Each global row's lists are a non-empty unique subset of the corresponding
target list. The target wins where the two disagree: a meta-task domain or
language outside the target list is replaced by one the target does list, and
the scenario is rebuilt around that replacement. Keep the meta-task's domain
and language only when the target list already contains them. Keep the union
of global `oracle_types` covering the target oracle types.

### Step 03: Local Diversification

Each slot varies on its own base, and the batch varies across bases. Vary
`mechanism`, `angle`, and `input` across slots; `entrypoint` is fixed by the
base and must not be varied away from it. The number of slots must equal
`generation.max_candidates`, one per global row. Use at least `min(N, 3)`
distinct mechanisms. `angle` is a free kebab for local flavor; mechanism is
the batch diversity axis. For hard/ultra batches with `require_mode_diversity`,
also vary `failure.mode` across slots when the allowed induced_modes set has
more than one entry.

`entrypoint` comes from the bound meta-task. Do not pull an entrypoint from the
seed fingerprint, and do not reuse one base's entrypoint on another base's slot.

Do not dress a thin batch up as three tasks. If two selected scenarios are one
hard interaction with the nouns replaced, phase 02 did not filter that batch,
and this phase cannot send it back: a missing handoff fails the phase. Keep
one of them. Re-base each dropped row on a new scenario whose relation is not
that interaction, and say so in `base.start_state`. Do not add a coupling that
makes the reskin look like a new task.

### Step 04: Complexification

Every slot is compound. **Failure-first** complexification: plan difficulty as
structure, not as axis count or opaque prose. A slot carries two hardnesses,
and they stack. Neither replaces the other.

- The carrier, from phase 01, realized through the bound meta-task's
  `first_reading` and `lands`. A `trap` carrier becomes the slot's `failure`:
  `first_reading` is the shallow path, `lands` is why it stays broken. An
  `inherent` carrier becomes the slot's `coupling`: the work is hard because
  the constraints have to hold together. Do not add a shallow path an inherent
  carrier does not have.
- The band contract, from `target.difficulty` and `docs/difficulty.md`. Add the
  amplifiers and the accept kills the band requires on top of the carrier. An
  amplifier that only restates the carrier is not an amplifier. An amplifier
  that replaces the carrier drops the hardness phase 02 kept.

Order the work:

1. **Coupling (required).** Object with `a`, `b`, `interaction`, `residue`.
   Name two constraints the agent must satisfy together, the causal chain or
   state transition that joins them, and what a plausible partial fix leaves
   broken. Ultra may instead use `constraints`, a list of `{id, text}` with 2
   or 3 items, keeping `interaction` and `residue`. The third must share state
   with both others, so repairing any one leaves the other two broken. A third
   independent check is a longer checklist, not ultra. Hard stays on `a` and
   `b`.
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
   meta-task's deployment already runs a continuous checker during the repair.

Closed amplifier axes and what their `plant` text must name:

- `long-horizon`: components and state transitions the reasoning must cross.
- `complex-environment`: joint behavior no single file explains. Phase 04
  writes that environment; do not assume a shared base image.
- `compound-task`: second domain from the parent global row that changes the
  correct repair.
- `cyclic-dependency`: what a minimal local fix leaves broken and which
  further failure that fix causes.
- `false-shortcut`: locally consistent repair that survives a shallow check
  and the acceptance condition under which it fails.
- `live-constraint`: invariant the new environment will check continuously.
- `evidence-ambiguity`: >=2 explanations the phenomena support and the
  observation that distinguishes them (do not reveal which is correct).

Each coupling / failure / amplifier text is a design input for phase 04, not
phrasing for the task-solving agent. Say what phase 04 must realize and what
its instruction must not reveal.

Domain expertise outside the meta-task's stack is not difficulty. Do not
ground a slot on rate tables, regulatory formulas, or specialist terminology
the scenario does not contain. Withholding logs or reproduction clues does
not raise difficulty. Measure difficulty by the reasoning required before the
method is known. Once the approach is understood, carrying it out should be a
few hours, not weeks. Do not invent GPUs, resources, or external knowledge the
environment contract does not allow, and do not relabel `plan.difficulty`.

`angle` stays a free kebab naming the shape of the work, such as
`multi-stage-diagnosis`, `cascade-untangle`, `false-network-then-durability`,
or `ambiguous-evidence`. These are examples, not a closed list.

### Step 05: Harbor preview

Copy `target.deployment` onto `plan.deployment` first, then fill `deployment`
on every slot. Each requested axis picks one listed value per slot, and the
batch covers every listed value. The target wins: a `container` list of one
value overrides the meta-task's `deployment`, and that row's `base` is rewritten
to match, with the rebuild recorded in `base.start_state` for phase 04 to
perform. A list of both follows the meta-task. `mcp` is `none` unless the
target requested it.

### Step 06: self-check

Before the contract gate, reject any hard/ultra slot where:

- one keyword search plus one file edit would pass
- later_probe is available on the first command
- shallow green equals the joint invariant
- an amplifier does not change the correct repair
- failure mode is missing its required amplifier family
- accept.reject paths are existence / exit-0 / parse-only
- a kept row's scenario differs from its bound meta-task. A row re-based
  because the batch was a noun swap is not this failure

Run:

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 03_semina_plan
python /opt/terminaltraj/scripts/phase_contract.py check-semina-plan \
  /synthesis/input/target_spec.json \
  /synthesis/state/03_semina_plan.json \
  /synthesis/state/02_meta_brainstorm.json
```

Fix every error before stopping.

## GATE

The only phase output is the validated `03_semina_plan.json`. Seal it with the
phase test; leave candidate and verifier files for later phases.
