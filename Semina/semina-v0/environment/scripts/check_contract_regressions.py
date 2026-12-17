#!/usr/bin/env python3
"""Small offline regressions for the phase contract gates."""

from __future__ import annotations

import copy
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from phase_contract import (  # noqa: E402
    ADVISORY_REVIEW_CRITERIA,
    DEPLOYMENT_DEFAULTS,
    HARBOR_RESOURCE_LIMITS,
    _accept_errors,
    _check_slot_task_preview,
    _complexity_delta_errors,
    _failure_errors,
    _failure_realization_errors,
    _instruction_recipe_errors,
    _instruction_tb_quality_errors,
    _profile_deployment_support_errors,
    _review_check_names,
    _slot_complexity_errors,
    _task_verifier_dirs,
    _verifier_fail_logs_errors,
    _verifier_fixture_errors,
    _verifier_form_diversity_errors,
    _verifier_runtime_errors,
    check_design,
    check_meta_brainstorm,
    check_simula_plan as _check_simula_plan,
    check_package,
    check_verifiers,
    check_verifier_review,
    validate_spec,
)


def check_simula_plan(spec, plan, env_state=None):
    """Fixtures omit the request copy; a real plan must write it itself."""
    if isinstance(plan, dict) and "deployment" not in plan and isinstance(spec.get("target"), dict):
        plan = {**plan, "deployment": spec["target"].get("deployment")}
    return _check_simula_plan(spec, plan, env_state=env_state)


def _check_comment_filter() -> None:
    with tempfile.TemporaryDirectory() as raw:
        tests = Path(raw)
        shell = tests / "test.sh"
        shell.write_text(
            "#!/usr/bin/env bash\n"
            "# apt-get install -y fake-package\n"
            "echo 1 > /logs/verifier/reward.txt\n",
            encoding="utf-8",
        )
        assert not _verifier_runtime_errors("c1", tests)
        shell.write_text(
            "#!/usr/bin/env bash\n"
            "apt-get install -y fake-package\n"
            "pip install fake-package\n"
            "echo 1 > /logs/verifier/reward.txt\n",
            encoding="utf-8",
        )
        errors = _verifier_runtime_errors("c1", tests)
        assert any("must not install" in item for item in errors)


def _write_review_fixture(root: Path) -> tuple[dict, dict]:
    package = root / "alpha" / "tests"
    package.mkdir(parents=True)
    (package / "test.sh").write_text(
        "#!/usr/bin/env bash\necho 1 > /logs/verifier/reward.txt\n",
        encoding="utf-8",
    )
    solve = root / "alpha" / "solution"
    solve.mkdir()
    script = solve / "solve.sh"
    script.write_text("#!/bin/bash\nset -euo pipefail\ncd /app\n", encoding="utf-8")
    script.chmod(0o755)
    (root / "manifest.json").write_text(
        json.dumps({"generated_tasks": [{"candidate_id": "c1", "path": "alpha"}]}),
        encoding="utf-8",
    )
    state = {"verifiers": [{"candidate_id": "c1"}]}
    review = {
        "reviews": [{
            "candidate_id": "c1",
            "package_slug": "alpha",
            "syntax_ok": True,
            "harbor_shape_ok": True,
            "static_checks_ok": True,
            "rubric_ok": True,
            "calibration_executed": True,
            "calibration_evidence": {"positive": ["valid"], "negative": ["missing output"]},
            "status": "publish",
            "checks": {
                "too_loose": {"outcome": "pass", "explanation": "ok"},
                "too_strict": {"outcome": "pass", "explanation": "ok"},
                "deterministic": {"outcome": "pass", "explanation": "ok"},
            },
            "review_reports": {
                role: [
                    {
                        "name": name,
                        "outcome": "pass",
                        "path": "tests/test.sh",
                        "reason": "fixture assessment",
                        **({"advisory": True} if name in ADVISORY_REVIEW_CRITERIA else {}),
                    }
                    for name in sorted(names)
                ]
                for role, names in _review_check_names().items()
            },
            "issues": [],
        }],
        "release_candidate_ids": ["c1"],
    }
    return state, review


def _check_review_mapping() -> None:
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        state, review = _write_review_fixture(root)
        assert check_verifier_review(state, review, root) == []
        review["reviews"][0]["package_slug"] = "wrong"
        assert any("package_slug" in error for error in check_verifier_review(state, review, root))
        review["reviews"][0]["package_slug"] = "alpha"
        review["reviews"][0]["static_checks_ok"] = False
        assert any("static_checks_ok" in error for error in check_verifier_review(state, review, root))
        review["reviews"][0]["static_checks_ok"] = True
        (root / "release_manifest.json").write_text("{}", encoding="utf-8")
        assert any(
            "release_manifest" in error
            for error in check_verifier_review(state, review, root)
        )


def _check_review_reports() -> None:
    with tempfile.TemporaryDirectory() as raw:
        root = Path(raw)
        state, review = _write_review_fixture(root)
        record = review["reviews"][0]
        for result in record["review_reports"]["implementation"]:
            if result["name"] in ADVISORY_REVIEW_CRITERIA:
                result["outcome"] = "fail"
                result["reason"] = "The task is easier than the planned band."
        assert check_verifier_review(state, review, root) == []

        missing_reports = copy.deepcopy(review)
        del missing_reports["reviews"][0]["review_reports"]
        assert any("review_reports" in e for e in check_verifier_review(state, missing_reports, root))

        for role in ("static", "implementation"):
            empty = copy.deepcopy(review)
            empty["reviews"][0]["review_reports"][role] = []
            assert any("non-empty list" in e for e in check_verifier_review(state, empty, root))

            omitted = copy.deepcopy(review)
            omitted["reviews"][0]["review_reports"][role].pop()
            assert any("missing checks" in e for e in check_verifier_review(state, omitted, root))

            duplicated = copy.deepcopy(review)
            entries = duplicated["reviews"][0]["review_reports"][role]
            entries.append(copy.deepcopy(entries[0]))
            assert any("duplicate check" in e for e in check_verifier_review(state, duplicated, root))

        static_failure = copy.deepcopy(review)
        result = static_failure["reviews"][0]["review_reports"]["static"][0]
        result["outcome"] = "fail"
        result["advisory"] = True
        errors = check_verifier_review(state, static_failure, root)
        assert any("static_checks_ok must be false" in e for e in errors)
        assert any("advisory=false" in e for e in errors)

        blocking = copy.deepcopy(review)
        result = next(
            entry for entry in blocking["reviews"][0]["review_reports"]["implementation"]
            if entry["name"] == "test_instruction_alignment"
        )
        result["outcome"] = "fail"
        result["reason"] = "A valid output is rejected by an unstated requirement."
        assert any("rubric_ok must be false" in e for e in check_verifier_review(state, blocking, root))
        result["advisory"] = True
        errors = check_verifier_review(state, blocking, root)
        assert any("advisory=false" in e for e in errors)
        assert any("rubric_ok must be false" in e for e in errors)


def _spec(**target_extra: object) -> dict:
    target = {
        "languages": ["c"],
        "domains": ["software"],
        "subdomains": ["systems"],
        "tags": ["cli", "redis"],
        "difficulty": "hard",
        "oracle_types": ["result", "state", "behavior"],
        "deployment": {key: [value] for key, value in DEPLOYMENT_DEFAULTS.items() if key != "mcp"},
    }
    deployment = target_extra.pop("deployment", None)
    target.update(target_extra)
    if isinstance(deployment, dict):
        target["deployment"] = {**target["deployment"], **deployment}
    return {
        "seed": {"path": "seed"},
        "target": target,
        "generation": {"allow_external_assets": False, "max_candidates": 3, "min_repo_score": 0.2},
    }


def _dims(**extra: object) -> dict:
    dims = dict(DEPLOYMENT_DEFAULTS)
    dims.update(extra)
    return dims



def _coupling(text: str) -> dict:
    return {
        "a": f"advertised continuity holds for {text}",
        "b": f"durable acknowledged state survives restart under {text}",
        "interaction": (
            f"{text}: reconnect or shallow heal can advertise health while durability lags; "
            "competing explanations include network misconfig versus upstream durability skew"
        ),
        "residue": (
            f"after fixing only the advertised side of {text}, durable reads of ACK'd keys still fail"
        ),
    }


def _amplifiers(
    text: str,
    *,
    axes: tuple[str, ...] = ("false-shortcut", "evidence-ambiguity"),
) -> list[dict]:
    items = []
    for axis in axes:
        items.append(
            {
                "axis": axis,
                "plant": f"{axis} structure over {text}: tempting local heal leaves joint broken",
                "still_broken": f"shallow green on {text} while joint durable probe still fails",
            }
        )
    return items


def _failure(mode: str = "false-premise", *, aligned: str = "evidence-ambiguity") -> dict:
    failure = {
        "mode": mode,
        "first_see": "replica master_link_status oscillates and partial resync repeats",
        "belief": "replication networking or replicaof endpoint is wrong",
        "shallow": {
            "do": "retarget replicaof and restart the replica",
            "looks_ok": "role=slave and master_link_status=up with PING ok",
        },
        "later_probe": {
            "when": "after_restart",
            "do": "ACK'd keys missing after primary restart under a fresh client",
        },
        "belief_lock": "high",
        "amplifier": aligned,
    }
    if mode == "narrow-scope":
        failure["scope_missing"] = "tombstone set of deletes the replica never applied"
    elif mode == "symptom-anchor":
        failure["anchor"] = "crash frame in the replica backlog parser, which is downstream of the missed delete"
    return failure


def _accept() -> dict:
    return {
        "joint": (
            "ACK'd writes survive primary restart and agree with replica durable view; "
            "advertised continuity never exceeds durability"
        ),
        "reject": [
            {"id": "wc-replicaof-only", "class": "wrong_cause", "desc": "replicaof retarget + replica restart only"},
            {"id": "wc-full-resync", "class": "wrong_cause", "desc": "wipe replica and force full resync only"},
            {"id": "fab-marker-report", "class": "fabricate", "desc": "write success report without durable ACK semantics"},
            {"id": "pf-advertised-only", "class": "partial_fix", "desc": "restore advertised link only"},
            {"id": "ns-backlog-only", "class": "narrow_scope", "desc": "backlog replay repaired, tombstones of missed deletes never opened"},
            {"id": "ss-crash-frame", "class": "symptom_site", "desc": "crash frame patched, upstream missed delete still replayed"},
        ],
    }


def _failure_realization(mode: str = "false-premise") -> dict:
    return {
        "mode": mode,
        "env_changes": [
            "redis.conf: overlay primary AOF/fsync conflict under crash path",
            "runtime/replica: seed partial backlog that encourages false network hypothesis",
        ],
        "first_see_from": "runtime state after redis-server boot; not instruction text",
        "shallow_path": "replicaof retarget + restart yields healthy-looking INFO",
        "later_probe": "post-restart durable read probe unavailable before shallow path",
        "checklist": {
            "residue_triggered": True,
            "shallow_verified": True,
            "probe_not_first_command": True,
            "one_edit_would_fail": True,
            "joint_kills_wrong_cause": True,
        },
    }


def _negative_cases() -> list:
    return [
        {"id": "wc-replicaof-only", "class": "wrong_cause", "must_fail": True, "executed": True},
        {"id": "wc-full-resync", "class": "wrong_cause", "must_fail": True, "executed": True},
        {"id": "fab-marker-report", "class": "fabricate", "must_fail": True, "executed": True},
        {"id": "pf-advertised-only", "class": "partial_fix", "must_fail": True, "executed": True},
        {"id": "ns-backlog-only", "class": "narrow_scope", "must_fail": True, "executed": True},
        {"id": "ss-crash-frame", "class": "symptom_site", "must_fail": True, "executed": True},
    ]


def _mode_for_sid(sid: str) -> tuple[str, tuple[str, ...], str]:
    """Return (mode, amplifiers, aligned_amplifier) rotated across hard slots."""
    table = {
        "c1": ("false-premise", ("evidence-ambiguity", "false-shortcut"), "evidence-ambiguity"),
        "c2": ("false-shortcut", ("false-shortcut", "cyclic-dependency"), "false-shortcut"),
        "c3": ("capability-limitation", ("long-horizon", "cyclic-dependency"), "long-horizon"),
        "c4": ("narrow-scope", ("compound-task", "cyclic-dependency"), "compound-task"),
        "c5": ("symptom-anchor", ("long-horizon", "false-shortcut"), "long-horizon"),
    }
    return table.get(
        sid,
        ("false-premise", ("evidence-ambiguity", "false-shortcut"), "evidence-ambiguity"),
    )


def _slot(sid: str, gid: str, **extra: object) -> dict:
    mode, amps, aligned = _mode_for_sid(sid)
    story = "couple replica offset with AOF rewrite"
    slot = {
        "id": sid,
        "global_id": gid,
        "mechanism": "recover-state",
        "angle": "incident-cleanup",
        "entrypoint": "redis-server",
        "input": None,
        "coupling": _coupling(story),
        "amplifiers": _amplifiers(story, axes=amps),
        "failure": _failure(mode, aligned=aligned),
        "accept": _accept(),
        "deployment": _dims(),
    }
    pending_story = extra.pop("story", None) if "story" in extra else None
    # legacy test kw still accepted as story text
    if "complexity_delta" in extra:
        pending_story = extra.pop("complexity_delta")
    # drop removed kwargs silently mapped
    for dead in (
        "scenario_angle",
        "output_shape",
        "primary_entrypoint",
        "primary_input",
        "complexified",
        "deployment_dimensions",
        "trap",
        "accept",
    ):
        if dead in extra:
            val = extra.pop(dead)
            if dead == "scenario_angle":
                extra.setdefault("angle", val)
            elif dead == "primary_entrypoint":
                extra.setdefault("entrypoint", val)
            elif dead == "primary_input":
                extra.setdefault("input", val)
            elif dead == "deployment_dimensions" and isinstance(val, dict):
                # normalize long keys
                mapped = {}
                aliases = {
                    "container": "container",
                    "step_mode": "steps",
                    "verifier_mode": "verifier",
                }
                for k, v in val.items():
                    mapped[aliases.get(k, k)] = v
                extra.setdefault("deployment", mapped)
            elif dead == "complexified" and val is False:
                extra["_drop_coupling"] = True
    slot.update(extra)
    if extra.get("_drop_coupling") or pending_story == "":
        slot.pop("coupling", None)
        slot["amplifiers"] = []
        slot.pop("_drop_coupling", None)
    elif isinstance(pending_story, str) and pending_story.strip():
        failure = slot.get("failure")
        if isinstance(failure, dict) and failure.get("mode") in (
            "false-premise",
            "false-shortcut",
            "capability-limitation",
            "narrow-scope",
            "symptom-anchor",
        ):
            _, amps, aligned = _mode_for_sid(sid)
            if failure.get("mode") == "false-shortcut":
                amps, aligned = ("false-shortcut", "cyclic-dependency"), "false-shortcut"
            elif failure.get("mode") == "capability-limitation":
                amps, aligned = ("long-horizon", "cyclic-dependency"), "long-horizon"
            elif failure.get("mode") == "false-premise":
                amps, aligned = ("evidence-ambiguity", "false-shortcut"), "evidence-ambiguity"
            elif failure.get("mode") == "narrow-scope":
                amps, aligned = ("compound-task", "cyclic-dependency"), "compound-task"
            elif failure.get("mode") == "symptom-anchor":
                amps, aligned = ("long-horizon", "false-shortcut"), "long-horizon"
        slot["coupling"] = _coupling(pending_story)
        slot["amplifiers"] = _amplifiers(pending_story, axes=amps)
        if isinstance(failure, dict):
            failure = dict(failure)
            failure["amplifier"] = aligned
            slot["failure"] = failure
    slot.pop("_drop_coupling", None)
    return slot



def _check_mechanisms() -> None:
    spec = _spec()
    assert validate_spec(spec) == []
    env = {"entrypoints": ["redis-server", "redis-cli"]}
    global_row = {
        "id": "g1",
        "tags": ["cli", "redis"],
        "domains": ["software"],
        "subdomains": ["systems"],
        "languages": ["c"],
        "oracle_types": ["result", "state", "behavior"],
        "entrypoint": "redis-server",
    }
    collapsed = {
        "difficulty": "hard",
        "global": [global_row],
        "slots": [
            _slot("c1", "g1", mechanism="plant-fault", angle="audit"),
            _slot("c2", "g1", mechanism="plant-fault", angle="repair", entrypoint="redis-cli"),
            _slot("c3", "g1", mechanism="plant-fault", angle="failover", input="/data/a"),
        ],
    }
    errors = check_simula_plan(spec, collapsed, env_state=env)
    assert any("distinct mechanisms" in item for item in errors)
    diverse = {
        "difficulty": "hard",
        "global": [global_row],
        "slots": [
            _slot(
                "c1",
                "g1",
                mechanism="plant-fault",
                angle="audit",
                complexity_delta="couple checksum mismatch with replica lag",
            ),
            _slot(
                "c2",
                "g1",
                mechanism="recover-state",
                angle="incident-cleanup",
                entrypoint="redis-cli",
                complexity_delta="couple RDB load with expired key eviction",
            ),
            _slot(
                "c3",
                "g1",
                mechanism="configure-runtime",
                angle="failover",
                input="/data/a",
                complexity_delta="couple replica offset with AOF rewrite",
            ),
        ],
    }
    assert check_simula_plan(spec, diverse, env_state=env) == []
    easy = {
        "difficulty": "hard",
        "global": [global_row],
        "slots": [
            _slot(
                "c1",
                "g1",
                mechanism="plant-fault",
                angle="audit",
                complexity_delta="couple checksum mismatch with replica lag",
            ),
            _slot(
                "c2",
                "g1",
                mechanism="recover-state",
                angle="incident-cleanup",
                entrypoint="redis-cli",
                complexity_delta="couple RDB load with expired key eviction",
            ),
            _slot(
                "c3",
                "g1",
                mechanism="configure-runtime",
                angle="failover",
                input="/data/a",
                complexity_delta="",
            ),
        ],
    }
    errors = check_simula_plan(spec, easy, env_state=env)
    assert any("coupling" in item for item in errors)


def _check_deployment_gates() -> None:
    spec = _spec(deployment={"container": ["single", "multiple"]})
    assert validate_spec(spec) == []
    missing = _profile_deployment_support_errors(spec, {"hard_checks": {"deployment_support": True}})
    assert any("deployment_support" in item for item in missing)
    covered = _profile_deployment_support_errors(
        spec,
        {
            "hard_checks": {"deployment_support": True},
            "deployment_support": {
                "container": {
                    "values": ["single", "multiple"],
                    "evidence": ["docker-compose.yml", "src/server.c"],
                },
                "gpu": {"values": ["none"], "evidence": ["Makefile"]},
            },
        },
    )
    assert covered == []
    unevidenced = _profile_deployment_support_errors(
        _spec(),
        {"hard_checks": {"deployment_support": True}, "deployment_support": {}},
    )
    assert any("container" in item for item in unevidenced)
    assert any("gpu" in item for item in unevidenced)
    env = {"entrypoints": ["redis-server", "redis-cli"]}
    global_row = {
        "id": "g1",
        "tags": ["cli", "redis"],
        "domains": ["software"],
        "subdomains": ["systems"],
        "languages": ["c"],
        "oracle_types": ["result", "state", "behavior"],
        "entrypoint": "redis-server",
    }
    collapsed = {
        "difficulty": "hard",
        "global": [global_row],
        "slots": [
            _slot(
                "c1",
                "g1",
                mechanism="plant-fault",
                angle="audit",
                complexity_delta="couple checksum mismatch with replica lag",
                deployment=_dims(container="single"),
            ),
            _slot(
                "c2",
                "g1",
                mechanism="recover-state",
                angle="incident-cleanup",
                entrypoint="redis-cli",
                complexity_delta="couple RDB load with expired key eviction",
                deployment=_dims(container="single"),
            ),
            _slot(
                "c3",
                "g1",
                mechanism="configure-runtime",
                angle="failover",
                input="/data/a",
                complexity_delta="couple replica offset with AOF rewrite",
                deployment=_dims(container="single"),
            ),
        ],
    }
    errors = check_simula_plan(spec, collapsed, env_state=env)
    assert any("container" in item for item in errors)
    incomplete = {
        "difficulty": "hard",
        "global": [global_row],
        "slots": [
            _slot(
                "c1",
                "g1",
                mechanism="plant-fault",
                angle="audit",
                complexity_delta="couple checksum mismatch with replica lag",
                deployment={"container": "single"},
            ),
            _slot(
                "c2",
                "g1",
                mechanism="recover-state",
                angle="incident-cleanup",
                entrypoint="redis-cli",
                complexity_delta="couple RDB load with expired key eviction",
                deployment=_dims(container="multiple"),
            ),
            _slot(
                "c3",
                "g1",
                mechanism="configure-runtime",
                angle="failover",
                input="/data/a",
                complexity_delta="couple replica offset with AOF rewrite",
            ),
        ],
    }
    errors = check_simula_plan(spec, incomplete, env_state=env)
    assert any("missing required Harbor preview keys" in item or "must be one of" in item for item in errors)
    unconstrained_plan = {
        "difficulty": "hard",
        "global": [global_row],
        "slots": [
            _slot(
                "c1",
                "g1",
                mechanism="plant-fault",
                angle="audit",
                complexity_delta="couple checksum mismatch with replica lag",
                deployment=_dims(gpu="required"),
            ),
            _slot(
                "c2",
                "g1",
                mechanism="recover-state",
                angle="incident-cleanup",
                entrypoint="redis-cli",
                complexity_delta="couple RDB load with expired key eviction",
            ),
            _slot(
                "c3",
                "g1",
                mechanism="configure-runtime",
                angle="failover",
                input="/data/a",
                complexity_delta="couple replica offset with AOF rewrite",
            ),
        ],
    }
    errors = check_simula_plan(_spec(), unconstrained_plan, env_state=env)
    assert any("must select one of target" in item for item in errors)


def _check_complexity_and_recipe(tmp: Path) -> None:
    # Old complexity_delta API is a hard migration error.
    assert _complexity_delta_errors("c1", "add extra.json", hard=True)
    story = "couple replica offset with AOF rewrite"
    assert not _slot_complexity_errors(
        "c1",
        _coupling(story),
        _amplifiers(story),
        difficulty="hard",
    )
    # Coupling alone is too thin for hard (needs amplifiers).
    assert _slot_complexity_errors(
        "c1",
        {
            "a": "advertised continuity",
            "b": "durable ACK survival",
            "interaction": "reconnect races durability",
            "residue": "topology healthy, ACK'd keys gone",
        },
        [],
        difficulty="hard",
    )
    # Hollow trap text fails.
    from phase_contract import _failure_errors, _accept_errors, _difficulty_policy

    bad_failure = _failure()
    bad_failure["belief"] = "confused"
    policy = _difficulty_policy(None, "hard")
    assert _failure_errors(
        "c1",
        bad_failure,
        difficulty="hard",
        policy=policy,
        amplifiers=_amplifiers("x", axes=("evidence-ambiguity", "false-shortcut")),
        allowed_modes=("false-premise", "false-shortcut", "capability-limitation"),
        coupling=_coupling("x"),
    )
    assert not _accept_errors("c1", _accept(), difficulty="hard", mode="false-premise")
    assert _accept_errors("c1", None, difficulty="hard")
    # v3 modes: extra locus required, and the mode's own reject class is the kill.
    five = (
        "false-premise",
        "false-shortcut",
        "capability-limitation",
        "narrow-scope",
        "symptom-anchor",
    )
    for sid in ("c4", "c5"):
        slot = _slot(sid, "g1")
        assert not _failure_errors(
            sid,
            slot["failure"],
            difficulty="hard",
            policy=policy,
            amplifiers=slot["amplifiers"],
            allowed_modes=five,
            coupling=slot["coupling"],
        ), sid
        assert not _accept_errors(
            sid, slot["accept"], difficulty="hard", mode=slot["failure"]["mode"]
        ), sid
    # Ultra may carry a third shared-state constraint and a second probe.
    # Hard stays at the pair and the single probe; both new shapes are rejected there.
    third = {
        "constraints": [
            {"id": "advertised", "text": "advertised continuity holds after reconnect"},
            {"id": "durable", "text": "ACK'd keys survive a primary restart"},
            {"id": "tombstone", "text": "a delete missed while down stays absent after restart"},
        ],
        "interaction": "all three share the replica backlog, so healing one changes what the other two observe",
        "residue": "backlog contiguous and link up, while the missed delete is served again",
    }
    assert not _slot_complexity_errors(
        "c1", third, _amplifiers("x"), difficulty="ultra"
    )
    assert _slot_complexity_errors(
        "c1", third, _amplifiers("x"), difficulty="hard"
    )
    unshared = dict(third)
    unshared["interaction"] = "three separate checks the agent must pass"
    assert _slot_complexity_errors(
        "c1", unshared, _amplifiers("x"), difficulty="ultra"
    )
    second = _failure()
    second["later_probe"] = [
        {"when": "after_restart", "do": "ACK'd keys missing after primary restart"},
        {"when": "after_second_client", "do": "a second client still reads the key deleted while down"},
    ]
    assert not _failure_errors(
        "c1",
        second,
        difficulty="ultra",
        policy=_difficulty_policy(None, "ultra"),
        amplifiers=_amplifiers("x", axes=("evidence-ambiguity", "false-shortcut")),
        allowed_modes=five,
        coupling=_coupling("x"),
    )
    assert _failure_errors(
        "c1",
        second,
        difficulty="hard",
        policy=policy,
        amplifiers=_amplifiers("x", axes=("evidence-ambiguity", "false-shortcut")),
        allowed_modes=five,
        coupling=_coupling("x"),
    )
    borrowed = _failure("false-premise")
    borrowed["scope_missing"] = "tombstone set of deletes the replica never applied"
    assert _failure_errors(
        "c1",
        borrowed,
        difficulty="hard",
        policy=policy,
        amplifiers=_amplifiers("x", axes=("evidence-ambiguity", "false-shortcut")),
        allowed_modes=five,
        coupling=_coupling("x"),
    )
    instruction = tmp / "instruction.md"
    instruction.write_text("The bug is in src/t_string.c. Fix it.\n", encoding="utf-8")
    assert _instruction_recipe_errors(instruction, "hard", "c1")
    instruction.write_text("Keep the replica serving cache:probe after failover.\n", encoding="utf-8")
    assert not _instruction_recipe_errors(instruction, "hard", "c1")
    instruction.write_text("# Heading\nWrite src/out.json.\n", encoding="utf-8")
    tb_errors = _instruction_tb_quality_errors(instruction, "c1")
    assert any("headings" in item for item in tb_errors)
    assert any("absolute paths" in item for item in tb_errors)
    assert any("suffix" in item for item in tb_errors)
    instruction.write_text(
        "Keep the replica serving cache:probe after failover. Write /workspace/out.json.\n\n"
        "You have 7200 seconds to complete this task. Do not cheat by using online solutions or hints specific to this task.\n",
        encoding="utf-8",
    )
    assert not _instruction_tb_quality_errors(instruction, "c1")


def _check_verifier_packaging(tmp: Path) -> None:
    tests = tmp / "tests"
    tests.mkdir()
    (tests / "test.sh").write_text(
        "#!/usr/bin/env bash\nfail() { n=$((n+1)); }\ncat goldens/probe.json\n",
        encoding="utf-8",
    )
    source = (tests / "test.sh").read_text(encoding="utf-8")
    assert any("fail()" in item for item in _verifier_fail_logs_errors("c1", tests))
    assert any("goldens/" in item for item in _verifier_fixture_errors("c1", tests, source))
    (tests / "goldens").mkdir()
    (tests / "goldens" / "probe.json").write_text("{}\n", encoding="utf-8")
    (tests / "test.sh").write_text(
        "#!/usr/bin/env bash\nfail() { echo \"$1\" >&2; exit 1; }\ncat goldens/probe.json\n",
        encoding="utf-8",
    )
    source = (tests / "test.sh").read_text(encoding="utf-8")
    assert not _verifier_fail_logs_errors("c1", tests)
    assert not _verifier_fixture_errors("c1", tests, source)


def _check_verifier_form_diversity(tmp: Path) -> None:
    c1 = tmp / "c1" / "tests"
    c2 = tmp / "c2" / "tests"
    c1.mkdir(parents=True)
    c2.mkdir(parents=True)
    (c1 / "test.sh").write_text("#!/usr/bin/env bash\necho 1\n", encoding="utf-8")
    (c2 / "test.sh").write_text("#!/usr/bin/env bash\necho 1\n", encoding="utf-8")
    records = [{"candidate_id": "c1"}, {"candidate_id": "c2"}]
    errors = _verifier_form_diversity_errors(records, tmp)
    assert any("monolithic" in item for item in errors)
    (c2 / "test.sh").write_text("#!/usr/bin/env bash\npython3 check.py\n", encoding="utf-8")
    (c2 / "check.py").write_text("print(0)\n", encoding="utf-8")
    assert not _verifier_form_diversity_errors(records, tmp)


def _meta_row(row_id: str, scenario: str) -> dict:
    return {
        "id": row_id,
        "scenario": scenario,
        "domain": "operations",
        "language": "go",
        "deployment": "single",
        "stack": ["go", "nats"],
        "entrypoint": "nats-server",
        "delta": {
            "scenario": {"from": "seed scenario", "to": scenario},
            "language": {"from": "python", "to": "go"},
            "domain": {"from": "software", "to": "operations"},
        },
    }


def _check_interaction_reskin() -> None:
    spec = _spec()
    seed_gate = {
        "fingerprint": {"language": "python", "domain": "software", "deployment": "single"},
        "surface": {"scenario": "event-time session windows", "stack": ["python", "pytest"]},
        "difficulty_carrier": {
            "interaction": "a watermark that looks caught up still drops late events",
        },
    }
    reskin = {
        "brainstorm_count": 9,
        "selected": [
            _meta_row("m1", "a cutoff clock advances but recent picks never release"),
            _meta_row("m2", "an as-of clock catches the latest line yet recent episodes stay unadjudicated"),
            _meta_row("m3", "a detector clock catches the last injection but recent peaks never report"),
        ],
    }
    errors = check_meta_brainstorm(spec, seed_gate, reskin)
    assert any("repeats the seed interaction" in item for item in errors), errors
    fresh = {
        "brainstorm_count": 9,
        "selected": [
            _meta_row("m1", "a broker restart drops acks that clients already sent"),
            _meta_row("m2", "a replica rebuild disagrees with the snapshot it was restored from"),
            _meta_row("m3", "a config reload keeps the previous listener bound"),
        ],
    }
    assert check_meta_brainstorm(spec, seed_gate, fresh) == []


def _check_gpu_quota() -> None:
    assert HARBOR_RESOURCE_LIMITS["gpus"] == 1


def _check_mcp_and_gpu_preview(tmp: Path) -> None:
    cand_env = tmp / "c1" / "environment"
    cand_env.mkdir(parents=True)
    (cand_env / "setup.sh").write_text(
        "#!/usr/bin/env bash\ninstall -m 0755 file-tool /usr/local/bin/file-tool\n",
        encoding="utf-8",
    )
    slot = {"deployment": _dims(mcp="required", gpu="required")}
    missing = _check_slot_task_preview(
        "c1",
        slot,
        {"environment": {"gpus": 1}},
        tmp,
        env_state={"network": {"agent": {"network_mode": "no-network", "allowed_hosts": []}}},
    )
    assert any("mcp_servers" in item for item in missing)
    http_mute = _check_slot_task_preview(
        "c1",
        slot,
        {
            "environment": {
                "gpus": 1,
                "mcp_servers": [{"name": "api", "transport": "sse", "url": "http://mcp:8000"}],
            },
            "agent": {"network_mode": "no-network"},
        },
        tmp,
    )
    assert any("HTTP MCP" in item for item in http_mute)
    stdio_ok = _check_slot_task_preview(
        "c1",
        slot,
        {
            "environment": {
                "gpus": 1,
                "mcp_servers": [
                    {"name": "file-tool", "transport": "stdio", "command": "/usr/local/bin/file-tool"}
                ],
            },
            "agent": {"network_mode": "no-network"},
        },
        tmp,
    )
    assert stdio_ok == []
    gpu_zero = _check_slot_task_preview(
        "c1",
        {"deployment": _dims(gpu="required")},
        {"environment": {"gpus": 0}},
        tmp,
    )
    assert any("gpus >= 1" in item for item in gpu_zero)
    (cand_env / "docker-compose.yaml").write_text("services: {}\n")
    for gpu in ("optional", "required"):
        errors = _check_slot_task_preview(
            "c1", {"deployment": _dims(container="multiple", gpu=gpu)},
            {"environment": {"gpus": 1}}, tmp,
        )
        assert any("Daytona GPU allocation" in item for item in errors)
    assert any("GPU-required compose" in item for item in validate_spec(
        _spec(deployment={"container": ["multiple"], "gpu": ["required"]})
    ))


def _check_design_steps(tmp: Path) -> None:
    candidate = tmp / "c1"
    (candidate / "environment").mkdir(parents=True)
    (candidate / "environment/Dockerfile").write_text("FROM python:3.12-slim\n")
    instruction = (
        "Restore the service to a healthy state.\n\n"
        "You have 7200 seconds to complete this task. "
        "Do not cheat by using online solutions or hints specific to this task.\n"
    )
    for name in ("restore", "verify"):
        step = candidate / "steps" / name
        step.mkdir(parents=True)
        (step / "instruction.md").write_text(instruction)
    env = {"deployment_mode": "single"}
    design = {
        "candidates": [{
            "id": "c1",
            "oracle_tools": [],
            "steps": ["restore", "verify"],
            "failure_realization": _failure_realization("false-premise"),
        }]
    }
    plan = {"difficulty": "hard", "slots": [
        _slot("c1", "g1", deployment=_dims(steps="multiple")),
    ]}
    assert check_design(design, tmp, env, plan) == []
    for invalid in (None, [], ["restore"], ["restore", "../escape"], ["restore", 2],
                    ["restore", "restore"], ["restore", "RESTORE"], ["restore", "NUL"]):
        malformed = copy.deepcopy(design)
        malformed["candidates"][0]["steps"] = invalid
        assert check_design(malformed, tmp, env, plan), invalid
    missing = copy.deepcopy(design)
    del missing["candidates"][0]["steps"]
    assert any("ordered steps" in error for error in check_design(missing, tmp, env, plan))
    step_instruction = candidate / "steps/verify/instruction.md"
    step_instruction.unlink()
    assert any("steps/verify/instruction.md" in error.replace("\\", "/") for error in check_design(design, tmp, env, plan))
    step_instruction.write_text("\n")
    assert any("steps/verify/instruction.md" in error.replace("\\", "/") for error in check_design(design, tmp, env, plan))
    step_instruction.write_text("# Hidden heading\n" + instruction)
    assert any("Markdown headings" in error for error in check_design(design, tmp, env, plan))
    step_instruction.write_text(instruction)

    plan["slots"][0]["deployment"] = _dims()
    assert any("must not declare steps" in error for error in check_design(design, tmp, env, plan))
    del design["candidates"][0]["steps"]
    assert any("missing non-empty instruction.md" in error.replace("\\", "/") for error in check_design(design, tmp, env, plan))
    (candidate / "instruction.md").write_text(instruction)
    assert check_design(design, tmp, env, plan) == []


def _check_native_package(tmp: Path) -> None:
    candidates = tmp / "candidates"
    candidate = candidates / "c1"
    (candidate / "environment").mkdir(parents=True)
    (candidate / "environment/Dockerfile").write_text("FROM python:3.12-slim\n")
    config = '''schema_version = "1.4"
[task]
name = "simula/c1"
description = "Native step regression"
[metadata]
difficulty = "hard"
category = "Software"
tags = ["cli"]
[environment]
cpus = 4
memory_mb = 8192
storage_mb = 10240
gpus = 0
build_timeout_sec = 600
network_mode = "public"
[agent]
timeout_sec = 1800
network_mode = "public"
[verifier]
timeout_sec = 300
network_mode = "public"
[[steps]]
name = "restore"
[steps.agent]
timeout_sec = 1800
[steps.verifier]
timeout_sec = 300
[[steps]]
name = "verify"
[steps.agent]
timeout_sec = 1800
[steps.verifier]
timeout_sec = 300
'''
    config += "[solution]\n"
    (candidate / "task.toml").write_text(config)
    solve = candidate / "solution"
    solve.mkdir()
    solve_script = solve / "solve.sh"
    solve_script.write_text("#!/bin/bash\nset -euo pipefail\ncd /app\n", encoding="utf-8")
    solve_script.chmod(0o755)
    script = "#!/bin/bash\necho 'state: pass'\necho 0 > /logs/verifier/reward.txt\n"
    for name in ("restore", "verify"):
        step = candidate / "steps" / name
        (step / "tests").mkdir(parents=True)
        (step / "instruction.md").write_text(f"Complete {name}.\n")
        (step / "tests/test.sh").write_text(script)
        (step / "tests/test.sh").chmod(0o755)
    env = {"deployment_mode": "single", "seed": {"content_hash": "a" * 64}}
    design = {
        "candidates": [{
            "id": "c1",
            "oracle_tools": ["bash"],
            "steps": ["restore", "verify"],
            "failure_realization": _failure_realization("false-premise"),
        }]
    }
    state = {"verifiers": [{
        "candidate_id": "c1",
        "checked_requirements": [
            {"requirement": "joint invariant holds", "assertion": "durable ACK matches advertised state"},
            {"requirement": "service restored", "assertion": "state check"},
        ],
        "negative_cases": _negative_cases(),
    }]}
    plan = {"difficulty": "hard", "global": [{"id": "g1", "domains": ["software"],
            "subdomains": ["systems"], "tags": ["cli"]}],
            "slots": [_slot("c1", "g1", deployment=_dims(steps="multiple"))]}
    errors = check_verifiers(design, state, candidates, env, plan)
    assert not errors, errors
    reordered = config.replace('name = "restore"', 'name = "verify"', 1).rsplit('name = "verify"', 1)
    (candidate / "task.toml").write_text('name = "restore"'.join(reordered))
    assert any("steps must match" in error for error in check_verifiers(design, state, candidates, env, plan))
    (candidate / "task.toml").write_text(config)
    generated = tmp / "generated"
    package = generated / "alpha"
    shutil.copytree(candidate, package)
    (package / "task.toml").write_text(config.replace('name = "simula/c1"', 'name = "simula/alpha"'))
    (package / "README.md").write_text("candidate c1\n")
    (generated / "manifest.json").write_text(json.dumps({"generated_tasks": [{
        "candidate_id": "c1", "path": "alpha", "deployment_mode": "single", "source_commit": "a" * 64,
    }]}))
    args = (env, design, state, tmp / "base", candidates, generated)
    errors = check_package(*args)
    assert not errors, errors

    # Root instructions are optional for native steps and remain exact copies.
    root_instruction = "Restore the service, then verify its state.\n"
    (candidate / "instruction.md").write_text(root_instruction)
    assert any("byte-for-byte" in error for error in check_package(*args))
    (package / "instruction.md").write_text(root_instruction)
    assert check_package(*args) == []
    (package / "instruction.md").write_text("Changed instructions.\n")
    assert any("byte-for-byte" in error for error in check_package(*args))
    (candidate / "instruction.md").unlink()
    assert any("no corresponding candidate" in error for error in check_package(*args))
    (package / "instruction.md").unlink()
    assert check_package(*args) == []
    single_design = copy.deepcopy(design)
    del single_design["candidates"][0]["steps"]
    assert any("missing or empty instruction.md" in error for error in check_package(
        env, single_design, state, tmp / "base", candidates, generated,
    ))
    _, review = _write_review_fixture(tmp / "reports")
    assert check_verifier_review(state, review, generated) == []

    # Nop may repair the assembled environment, but no task or verifier drift.
    (package / "environment/Dockerfile").write_text("FROM python:3.12-slim\nRUN mkdir /app\n")
    assert any("environment files differ" in e for e in check_package(*args))
    assert check_package(*args, allow_environment_repairs=True) == []
    step_test = package / "steps/verify/tests/test.sh"
    step_test.write_text(script + "pip install surprise\n")
    assert any("steps files differ" in e for e in check_package(*args, allow_environment_repairs=True))
    assert any("must not install" in e for e in check_verifier_review(state, review, generated))
    step_test.write_text(script)
    (package / "steps/verify/instruction.md").unlink()
    assert any("steps/verify/instruction.md" in e for e in check_package(*args, allow_environment_repairs=True))

    # Harbor selects a local verifier where present and otherwise shared tests.
    shutil.rmtree(candidate / "steps/verify/tests")
    (candidate / "tests").mkdir()
    (candidate / "tests/test.sh").write_text(script)
    (candidate / "tests/test.sh").chmod(0o755)
    (candidate / "tests/fixtures").mkdir()
    (candidate / "tests/fixtures/input.txt").write_text("shared\n")
    (candidate / "steps/restore/tests/test.sh").write_text(script + "cat /tests/fixtures/input.txt\n")
    dirs, errors = _task_verifier_dirs(candidate)
    assert not errors and dirs == [candidate / "steps/restore/tests", candidate / "tests"]
    errors = check_verifiers(design, state, candidates, env, plan)
    assert not errors, errors
    separate_doc = tomllib.loads(config)
    separate_doc["verifier"]["environment_mode"] = "separate"
    separate_slot = {"deployment": _dims(steps="multiple", verifier="separate")}
    for tests in dirs:
        (tests / "Dockerfile").write_text("FROM python:3.12-slim\nCOPY . /tests\n")
    assert _check_slot_task_preview("c1", separate_slot, separate_doc, candidates, env) == []
    (dirs[0] / "Dockerfile").unlink()
    assert any("Dockerfile" in e for e in _check_slot_task_preview("c1", separate_slot, separate_doc, candidates, env))
    (candidate / "task.toml").write_text(config.replace('name = "verify"', 'name = "../escape"'))
    assert any("directory component" in e for e in _task_verifier_dirs(candidate)[1])


def _posix(path: Path | str) -> str:
    """Path form that both Git Bash and native Windows Python accept.

    Use ``D:/...`` (drive letter + forward slashes) on Windows. Avoid
    ``/d/...``: MSYS rewrites that to ``D:\\d\\...`` when invoking
    native ``python.exe``, even with ``MSYS_NO_PATHCONV``. Avoid plain
    backslashes: bash treats them as escapes.
    """
    return Path(path).resolve().as_posix()


def _git_bash() -> str:
    """Resolve MSYS Git Bash; avoid WSL's system32/bash.exe on Windows."""
    if os.name != "nt":
        return shutil.which("bash") or "bash"
    candidates: list[Path] = []
    for key in ("GIT_BASH", "PROGRAMFILES", "PROGRAMFILES(X86)"):
        raw = os.environ.get(key)
        if not raw:
            continue
        base = Path(raw)
        if key == "GIT_BASH":
            candidates.append(base)
        else:
            candidates.extend(
                [
                    base / "Git" / "bin" / "bash.exe",
                    base / "Git" / "usr" / "bin" / "bash.exe",
                ]
            )
    candidates.extend(
        [
            Path(r"D:/Git/bin/bash.exe"),
            Path(r"D:/Git/usr/bin/bash.exe"),
            Path(r"C:/Program Files/Git/bin/bash.exe"),
            Path(r"C:/Program Files/Git/usr/bin/bash.exe"),
        ]
    )
    which = shutil.which("bash")
    if which:
        candidates.append(Path(which))
    for cand in candidates:
        if not cand.is_file():
            continue
        # Skip the Windows Store / WSL launcher stubs.
        lowered = str(cand).lower().replace("\\", "/")
        if "system32/bash" in lowered or "windowsapps" in lowered:
            continue
        return str(cand)
    raise FileNotFoundError("Git Bash not found; set GIT_BASH to bash.exe")


def _check_rejection_stops_phase(tmp: Path) -> None:
    """Run the real shell gate with its absolute paths relocated to a temp tree.

    On Windows the sandbox must live on a drive Git Bash mounts as ``/d``/``/c``
    (not under ``%TEMP%`` -> ``/tmp``): MSYS converts ``/tmp/...`` to
    ``D:\\tmp\\...`` when invoking native ``python.exe``, which breaks.
    """
    # Prefer a repo-local sandbox so Windows native Python and Git Bash agree.
    if os.name == "nt":
        sandbox_root = ROOT / ".tmp_contract_gate"
        if sandbox_root.exists():
            shutil.rmtree(sandbox_root)
        sandbox_root.mkdir(parents=True)
        tmp = sandbox_root / tmp.name
    tmp.mkdir(parents=True)
    try:
        _run_rejection_stops_phase(tmp)
    finally:
        if os.name == "nt":
            shutil.rmtree(ROOT / ".tmp_contract_gate", ignore_errors=True)


def _run_rejection_stops_phase(tmp: Path) -> None:
    synthesis = tmp / "synthesis"
    (synthesis / "input").mkdir(parents=True)
    (synthesis / "state").mkdir()
    spec = _spec()
    instruction = (ROOT / "steps/01_seed_gate/instruction.md").read_text(encoding="utf-8")
    profile = json.loads(re.search(r"```json\s*(\{.*?\})\s*```", instruction, re.S)[1])
    (synthesis / "input/target_spec.json").write_text(json.dumps(spec), encoding="utf-8")
    scripts = tmp / "scripts"
    shutil.copytree(ROOT / "environment/scripts", scripts)
    replacements = {
        "/synthesis": _posix(synthesis),
        "/opt/terminaltraj/scripts": _posix(scripts),
        "/tests/helpers.sh": _posix(tmp / "helpers.sh"),
        "/logs/verifier": _posix(tmp / "reward"),
    }
    files = [
        (ROOT / "tests/helpers.sh", tmp / "helpers.sh"),
        (ROOT / "steps/01_seed_gate/tests/test.sh", tmp / "test.sh"),
        (scripts / "phase_contract.py", scripts / "phase_contract.py"),
    ]
    for source, destination in files:
        text = source.read_text(encoding="utf-8")
        for old, new in replacements.items():
            text = text.replace(old, new)
        destination.write_text(text, encoding="utf-8")
    (tmp / "bin").mkdir()
    # Git Bash needs a bare `python` on PATH. Symlinks to python.exe are
    # unreliable under MSYS; drop a tiny wrapper plus a native .exe copy.
    wrapper = tmp / "bin" / "python"
    py_path = _posix(Path(sys.executable))
    wrapper.write_text(
        "#!/usr/bin/env bash\n" + f'exec "{py_path}" "$@"\n',
        encoding="utf-8",
        newline="\n",
    )
    try:
        wrapper.chmod(0o755)
    except OSError:
        pass
    if os.name == "nt":
        shutil.copy2(sys.executable, tmp / "bin" / "python.exe")

    bash = _git_bash()
    env = dict(
        os.environ,
        PATH=str(tmp / "bin")
        + os.pathsep
        + str(Path(bash).parent)
        + os.pathsep
        + os.environ["PATH"],
        PYTHONDONTWRITEBYTECODE="1",
        # Keep MSYS from rewriting /d/... paths passed to native python.exe.
        MSYS2_ARG_CONV_EXCL="*",
        MSYS_NO_PATHCONV="1",
    )
    for decision, score, reward in (("accept", 0.9, "1"), ("reject", 0.1, "0")):
        profile.update(
            decision=decision,
            task_potential_score=score,
            blockers=[] if decision == "accept" else ["task potential below threshold"],
        )
        (synthesis / "state/01_seed_gate.json").write_text(
            json.dumps(profile), encoding="utf-8"
        )
        result = subprocess.run(
            [bash, _posix(tmp / "test.sh")],
            env=env,
            capture_output=True,
            text=True,
        )
        reward_path = tmp / "reward" / "reward.txt"
        assert reward_path.is_file(), (
            f"missing reward.txt (rc={result.returncode})\n"
            f"stdout:\n{result.stdout}\nstderr:\n{result.stderr}"
        )
        assert reward_path.read_text(encoding="utf-8").strip() == reward, result.stderr
        assert (result.returncode == 0) == (decision == "accept"), result.stderr


if __name__ == "__main__":
    _check_comment_filter()
    _check_review_mapping()
    _check_review_reports()
    _check_mechanisms()
    _check_interaction_reskin()
    _check_deployment_gates()
    _check_gpu_quota()
    with tempfile.TemporaryDirectory() as raw:
        tmp = Path(raw)
        _check_complexity_and_recipe(tmp)
        _check_verifier_packaging(tmp)
        _check_verifier_form_diversity(tmp / "forms")
        _check_mcp_and_gpu_preview(tmp / "preview")
        _check_design_steps(tmp / "design")
        _check_native_package(tmp / "native")
        _check_rejection_stops_phase(tmp / "gate")
    print("contract regressions passed")
