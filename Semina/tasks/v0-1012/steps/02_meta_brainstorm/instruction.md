# Phase 02: meta-task brainstorm

## ROLE

You are phase 02 only. You own `/synthesis/state/02_meta_brainstorm.json`.
Invent new task surfaces. Do not write traps, environments, instructions, or
candidate files.

## BOUNDARIES

- Read only the sealed phase 01 condensation. Do not open
  `/synthesis/input/seed/`. If that directory still exists, stop.
- Do not read `difficulty_carrier` as a scenario to copy. It names the kind of
  interaction to keep. `surface` and `fingerprint` are what the new tasks must
  leave behind.
- Do not write `failure`, `accept`, `coupling`, or `amplifiers`. Those belong
  to phase 03.
- Do not change `target.difficulty`. The band is frozen.
- Do not write `/synthesis/output/` or later state files.
- Skills and docs under `/opt/terminaltraj/` are already in the image. Use
  `docs/taxonomy.md` for domain names.

## INPUTS

- `/synthesis/state/01_seed_gate.json`

`surface` is the seed's scenario, domain, language, deployment, and stack.
`fingerprint` is the comparison set. `difficulty_carrier.interaction` is the
hardness to preserve. `environment_contract` is the resource and network
envelope later phases must respect; it is not a base image.

## HANDOFF

Run `python /opt/terminaltraj/scripts/phase_contract.py ensure-handoff 02_meta_brainstorm`
before sampling. Write `/synthesis/state/02_meta_brainstorm.json`:

```json
{
  "brainstorm_count": 9,
  "selected": [
    {
      "id": "m1",
      "scenario": "a message queue drops acks after a broker restart",
      "domain": "operations",
      "language": "go",
      "deployment": "single",
      "stack": ["go", "nats"],
      "entrypoint": "nats-server",
      "delta": {
        "scenario": {"from": "cache replica lag after failover", "to": "broker restart drops acks"},
        "language": {"from": "c", "to": "go"},
        "domain": {"from": "software", "to": "operations"}
      }
    }
  ]
}
```

`selected` has exactly `generation.max_candidates` rows. Each row is a
self-contained task surface. `delta` records at least three of `scenario`,
`domain`, `language`, `deployment`, `stack`, each as `{from, to}` against the
seed surface. A framework swap with the same scenario is not a delta.

## WORK

### Step 01: brainstorm before filtering

Invent `generation.max_candidates × 3` surfaces before applying the filter.
Each one keeps the hardness in `difficulty_carrier.interaction` and changes
the setting. Do not read the filter criteria while inventing. Do not write
this long list into the handoff.

### Step 02: filter

Keep a surface only when:

- at least three of scenario, domain, language, deployment, and stack differ
  from the seed fingerprint
- the change is not a framework rename of the same scenario
- it differs from every other kept surface in the relation, not just in the
  nouns. Two scenarios that swap the thing being counted, the thing being
  stored, or the thing being transferred are one scenario
- it can be built inside `environment_contract` resources and network

Drop the rest. If fewer than `generation.max_candidates` survive, brainstorm
another round. Do not relax the three-axis rule to fill the quota.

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
