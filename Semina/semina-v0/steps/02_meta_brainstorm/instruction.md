# Phase 02: meta-task brainstorm

## ROLE

You are phase 02 only. You own `/synthesis/state/02_meta_brainstorm.json`.
Invent new task surfaces. Do not write traps, environments, instructions, or
candidate files.

## BOUNDARIES

- Read only the sealed phase 01 condensation. Do not open
  `/synthesis/input/seed/`. If that directory still exists, stop.
- `difficulty_carrier.interaction` is the hardness to keep, and it names no
  setting. Do not copy it into a scenario, and do not copy `surface` or
  `fingerprint` into one either.
- Do not write `failure`, `accept`, `coupling`, or `amplifiers`. Those belong
  to phase 03.
- Do not change `target.difficulty`. The band is frozen.
- Do not write `/synthesis/output/` or later state files.
- Skills and docs under `/opt/terminaltraj/` are already in the image. Use
  `docs/taxonomy.md` for domain names.

## INPUTS

- `/synthesis/state/01_seed_gate.json`

`difficulty_carrier` is the hardness to keep. `source` says which kind:
`trap`, where the obvious repair lands short, or `inherent`, where the work
is hard on its own. `interaction` names that relation and names no setting.
`character` is its shape. `surface` and `fingerprint` are the seed, and the
new tasks leave both behind. `environment_contract` is the resource and
network envelope the new tasks must fit.

## HANDOFF

Run `python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 02_meta_brainstorm`
before sampling. Write `/synthesis/state/02_meta_brainstorm.json`.

`selected` has exactly `generation.max_candidates` rows. The example below
shows the shape, not a batch to copy: its three rows differ in scenario,
domain, language, and stack, and none of them is another's nouns replaced.
Write your own.

```json
{
  "brainstorm_count": 9,
  "selected": [
    {
      "id": "m1",
      "scenario": "a broker acknowledges a publish, then loses it across a restart because the ack was sent before the record reached disk",
      "first_reading": "the restart dropped in-flight acks, so replay the unacked tail",
      "lands": "the replay re-delivers records the broker had already acknowledged, and consumers that deduplicated on the ack now drop the only copy",
      "domain": "software",
      "language": "go",
      "deployment": "single",
      "stack": ["go", "nats"],
      "entrypoint": "nats-server",
      "delta": {
        "scenario": {"from": "<seed surface.scenario>", "to": "an ack is sent before the record reaches disk"},
        "domain": {"from": "<seed surface.domain>", "to": "software"},
        "language": {"from": "<seed surface.language>", "to": "go"},
        "stack": {"from": ["<seed surface.stack>"], "to": ["go", "nats"]}
      }
    },
    {
      "id": "m2",
      "scenario": "a build cache reports a target current because its inputs hashed equal, while the compiler it invokes was replaced underneath",
      "first_reading": "the inputs changed, so invalidate the cache entry and rebuild",
      "lands": "the rebuild uses the new compiler but writes a result the old cache key still covers, so the next build restores the stale result",
      "domain": "software",
      "language": "rust",
      "deployment": "single",
      "stack": ["rust", "cargo"],
      "entrypoint": "cargo",
      "delta": {
        "scenario": {"from": "<seed surface.scenario>", "to": "a cache key covers a compiler it does not hash"},
        "domain": {"from": "<seed surface.domain>", "to": "software"},
        "language": {"from": "<seed surface.language>", "to": "rust"},
        "stack": {"from": ["<seed surface.stack>"], "to": ["rust", "cargo"]}
      }
    },
    {
      "id": "m3",
      "scenario": "a replicated counter accepts a write on the node the client reached, and a failover promotes a node that never saw it",
      "first_reading": "the promoted node is behind, so copy the leader's state across before serving",
      "lands": "the copy finishes against a leader that has since accepted more writes, and the promoted node serves a state no single node ever held",
      "domain": "operations",
      "language": "java",
      "deployment": "multiple",
      "stack": ["java", "junit"],
      "entrypoint": "java",
      "delta": {
        "scenario": {"from": "<seed surface.scenario>", "to": "a promotion copies state that keeps moving"},
        "domain": {"from": "<seed surface.domain>", "to": "operations"},
        "language": {"from": "<seed surface.language>", "to": "java"},
        "deployment": {"from": "<seed surface.deployment>", "to": "multiple"},
        "stack": {"from": ["<seed surface.stack>"], "to": ["java", "junit"]}
      }
    }
  ]
}
```

Each row is a self-contained task surface.

- `scenario` is the setting in two or three sentences. It names the setting's
  own things. It does not name the seed's.
- `first_reading` is what the scenario points a capable model at. For a `trap`
  carrier that is the repair that lands short. For an `inherent` carrier that
  is the real work, and it is already hard.
- `lands` is the row's own hardness, and it keeps the relation in
  `difficulty_carrier.interaction` without using its words. For a `trap`
  carrier, the repair looks done while a later check fails, or it fixes the
  reported symptom and breaks something the scenario never stated. For an
  `inherent` carrier, the work stays hard after the reading: the change is
  not determined until several constraints are held at once. Do not invent a
  trap an inherent carrier does not have.
- `delta` records at least three of `scenario`, `domain`, `language`,
  `deployment`, `stack`, each as `{from, to}` against the seed surface. Take
  `from` from the seed. A framework swap with the same scenario is not a delta.

## WORK

### Step 01: brainstorm before filtering

Invent `generation.max_candidates × 3` surfaces before applying the filter.
For each one, write the setting first and the reading second. The setting
comes from `docs/taxonomy.md`, not from the seed's domain. Match the carrier's
`source`: a `trap` carrier needs a repair that lands short, an `inherent`
carrier needs work that is hard on its own. Do not read the filter criteria
while inventing. Do not write this long list into the handoff.

### Step 02: filter

Keep a surface only when:

- at least three of scenario, domain, language, deployment, and stack differ
  from the seed fingerprint
- the change is not a framework rename of the same scenario
- a reader who has not seen the seed cannot tell from the scenario which seed
  it came from
- it differs from every other kept surface in the relation, not just in the
  nouns. Two scenarios that swap the thing being counted, the thing being
  stored, or the thing being transferred are one scenario
- it can be built inside `environment_contract` resources and network

Drop the rest. If fewer than `generation.max_candidates` survive, brainstorm
another round. Do not relax a rule to fill the quota.

### Step 03: self-check

```bash
python /opt/terminaltraj/scripts/phase_contract.py require-handoff 02_meta_brainstorm
python /opt/terminaltraj/scripts/phase_contract.py check-meta-brainstorm \
  /synthesis/input/target_spec.json \
  /synthesis/state/01_seed_gate.json \
  /synthesis/state/02_meta_brainstorm.json
```

Fix every error before stopping.

## GATE

The only phase output is the validated `02_meta_brainstorm.json`. It names
scenarios. It does not name traps.
