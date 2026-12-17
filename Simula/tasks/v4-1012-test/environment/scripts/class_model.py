#!/usr/bin/env python3
"""Closed class model for every enumerated Simula field.

Each entry names the JSON field, the object it lives on, and every legal
value. Free-text fields (angle, coupling prose, plant, desc) are absent on
purpose: they are not classes. `phase_contract.py` keeps the canonical tuples
and imports this module's aliases, so a new value is added in one place.

Values marked derived are not stored; they are computed from a stored class.
"""

from __future__ import annotations

CLASS_MODEL: dict[str, dict[str, object]] = {
    # --- target spec ---
    "target.difficulty": {
        "object": "target_spec.target",
        "values": ("easy", "medium", "hard", "ultra"),
    },
    "target.oracle_types[]": {
        "object": "target_spec.target",
        "values": ("result", "state", "behavior"),
    },
    "target.domains[]": {
        "object": "target_spec.target",
        "values": ("science", "software", "ml", "operations", "security", "hardware", "media"),
    },
    "target.induced_modes[]": {
        "object": "target_spec.target",
        "values": (
            "false-premise",
            "false-shortcut",
            "capability-limitation",
            "narrow-scope",
            "symptom-anchor",
        ),
        "note": "omitted means all five; a listed subset narrows the batch",
    },
    "target.complexity_axes[]": {
        "object": "target_spec.target",
        "values": (
            "coupling",
            "long-horizon",
            "complex-environment",
            "compound-task",
            "cyclic-dependency",
            "false-shortcut",
            "live-constraint",
            "evidence-ambiguity",
        ),
        "note": "coupling is always required and is not an amplifier",
    },
    "target.difficulty_policy.min_belief_lock": {
        "object": "target_spec.target.difficulty_policy",
        "values": ("low", "medium", "high"),
    },
    "target.mechanisms[]": {
        "object": "target_spec.target",
        "values": (
            "plant-fault",
            "recover-state",
            "reimplement",
            "configure-runtime",
            "build-matrix",
            "protocol-decode",
        ),
    },
    # --- plan: global row ---
    "plan.difficulty": {
        "object": "03_simula_plan",
        "values": ("easy", "medium", "hard", "ultra"),
        "note": "frozen from target.difficulty; later phases must not relabel it",
    },
    "global.oracle_types[]": {
        "object": "plan.global[]",
        "values": ("result", "state", "behavior"),
    },
    "global.domains[]": {
        "object": "plan.global[]",
        "values": ("science", "software", "ml", "operations", "security", "hardware", "media"),
    },
    # --- plan: slot identity ---
    "slot.mechanism": {
        "object": "plan.slots[]",
        "values": (
            "plant-fault",
            "recover-state",
            "reimplement",
            "configure-runtime",
            "build-matrix",
            "protocol-decode",
        ),
    },
    # --- plan: deployment (five keys, each its own class) ---
    "slot.deployment.container": {
        "object": "plan.slots[].deployment",
        "values": ("single", "multiple"),
    },
    "slot.deployment.steps": {
        "object": "plan.slots[].deployment",
        "values": ("single", "multiple"),
    },
    "slot.deployment.verifier": {
        "object": "plan.slots[].deployment",
        "values": ("separate", "inline"),
    },
    "slot.deployment.gpu": {
        "object": "plan.slots[].deployment",
        "values": ("none", "optional", "required"),
    },
    "slot.deployment.mcp": {
        "object": "plan.slots[].deployment",
        "values": ("none", "optional", "required"),
    },
    # --- plan: amplifiers ---
    "amplifiers[].axis": {
        "object": "plan.slots[].amplifiers[]",
        "values": (
            "long-horizon",
            "complex-environment",
            "compound-task",
            "cyclic-dependency",
            "false-shortcut",
            "live-constraint",
            "evidence-ambiguity",
        ),
        "note": "coupling is not a legal amplifier axis",
    },
    # --- plan: failure ---
    "failure.mode": {
        "object": "plan.slots[].failure",
        "values": (
            "false-premise",
            "false-shortcut",
            "capability-limitation",
            "narrow-scope",
            "symptom-anchor",
        ),
    },
    "failure.later_probe.when": {
        "object": "plan.slots[].failure.later_probe",
        "values": (
            "after_shallow_green",
            "after_restart",
            "after_failover",
            "after_second_client",
            "after_durable_probe",
        ),
    },
    "failure.belief_lock": {
        "object": "plan.slots[].failure",
        "values": ("low", "medium", "high"),
        "note": "optional; omit when it only restates the band floor",
    },
    "failure.amplifier": {
        "object": "plan.slots[].failure",
        "values": (
            "long-horizon",
            "complex-environment",
            "compound-task",
            "cyclic-dependency",
            "false-shortcut",
            "live-constraint",
            "evidence-ambiguity",
        ),
        "note": "must also appear in this slot's amplifiers[].axis",
    },
    # --- plan: accept.reject ---
    "accept.reject[].class": {
        "object": "plan.slots[].accept.reject[]",
        "values": ("wrong_cause", "fabricate", "partial_fix", "narrow_scope", "symptom_site"),
    },
    # --- phase 04 ---
    "failure_realization.mode": {
        "object": "04_task_design.candidates[].failure_realization",
        "values": (
            "false-premise",
            "false-shortcut",
            "capability-limitation",
            "narrow-scope",
            "symptom-anchor",
        ),
        "note": "must equal the sealed slot.failure.mode",
    },
    # --- phase 05 ---
    "negative_cases[].class": {
        "object": "05_verifier.verifiers[].negative_cases[]",
        "values": ("wrong_cause", "fabricate", "partial_fix", "narrow_scope", "symptom_site"),
        "note": "must match the sealed accept.reject entry with the same id",
    },
    # --- phase 01 / 02 ---
    "profile.decision": {
        "object": "01_repo_profile_gate",
        "values": ("accept", "reject"),
    },
    "score.decision": {
        "object": "01_repo_profile_gate",
        "values": ("accept", "reject"),
    },
    "environment.deployment_mode": {
        "object": "02_environment",
        "values": ("single", "compose"),
    },
    "network.*.network_mode": {
        "object": "02_environment.network",
        "values": ("public", "no-network", "allowlist"),
    },
    "network.verifier.network_mode": {
        "object": "02_environment.network.verifier",
        "values": ("public", "no-network"),
        "note": "verifier may not use allowlist",
    },
    "build.status": {
        "object": "02_environment.build",
        "values": ("passed", "failed"),
    },
    "build.mode": {
        "object": "02_environment.build",
        "values": ("docker", "static"),
    },
    "mcp_servers[].transport": {
        "object": "task.toml environment.mcp_servers[]",
        "values": ("sse", "streamable-http", "stdio"),
    },
    # --- phase 07 ---
    "review.status": {
        "object": "07_review.candidates[]",
        "values": ("publish", "revise", "reject"),
    },
    "review.checks.*.outcome": {
        "object": "07_review.candidates[].checks",
        "values": ("pass", "fail", "not_applicable"),
    },
    "review_reports role": {
        "object": "07_review.candidates[].review_reports",
        "values": ("static", "implementation"),
    },
    "verifier.environment_mode": {
        "object": "task.toml verifier",
        "values": ("separate", "isolated"),
        "note": "only consulted when slot.deployment.verifier is separate",
    },
}

# Derived, not stored. Kept here so a reader can see which class a mode owns
# without opening the validator.
MODE_OWNED_REJECT_CLASS = {
    "false-premise": "wrong_cause",
    "false-shortcut": "partial_fix",
    "capability-limitation": "partial_fix",
    "narrow-scope": "narrow_scope",
    "symptom-anchor": "symptom_site",
}
MODE_AMPLIFIER_FAMILY = {
    "false-premise": ("evidence-ambiguity",),
    "false-shortcut": ("false-shortcut",),
    "capability-limitation": ("cyclic-dependency", "live-constraint", "long-horizon"),
    "narrow-scope": ("compound-task", "complex-environment"),
    "symptom-anchor": ("evidence-ambiguity", "long-horizon"),
}
MODE_EXTRA_FIELD = {
    "narrow-scope": "scope_missing",
    "symptom-anchor": "anchor",
}
# Ultra slots must carry at least one amplifier from this subset.
FEEDBACK_AMPLIFIER_CLASS = ("cyclic-dependency", "false-shortcut", "live-constraint")


def values(field: str) -> tuple[str, ...]:
    """Return the closed value tuple for a field path in CLASS_MODEL."""
    entry = CLASS_MODEL[field]
    return tuple(entry["values"])  # type: ignore[arg-type]


def main() -> None:
    width = max(len(name) for name in CLASS_MODEL)
    for name, entry in CLASS_MODEL.items():
        joined = " | ".join(entry["values"])  # type: ignore[arg-type]
        print(f"{name:<{width}}  {joined}")


if __name__ == "__main__":
    main()
