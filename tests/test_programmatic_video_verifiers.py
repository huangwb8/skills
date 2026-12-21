"""Static and loader checks for the programmatic-video semantic Verifier Packs."""

from __future__ import annotations

import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills/beta/programmatic-video"
VERIFIERS = SKILL / "references/verifiers"

EXPECTED = {
    "bensz.video.master-conformance": ("master-conformance", True, "script"),
    "bensz.video.intent-clarity": ("intent-clarity", False, "agent"),
    "bensz.video.visual-hierarchy": ("visual-hierarchy", False, "agent"),
    "bensz.video.motion-meaning": ("motion-meaning", False, "agent"),
}


def test_index_and_runtime_declarations_match() -> None:
    index = json.loads((VERIFIERS / "index.json").read_text(encoding="utf-8"))
    entries = {item["id"]: item for item in index["entries"]}
    assert set(entries) == set(EXPECTED)

    config = (SKILL / "config.yaml").read_text(encoding="utf-8")
    for verifier_id, (directory, required, component_type) in EXPECTED.items():
        entry = entries[verifier_id]
        assert entry["directory"] == directory
        assert entry["version"] == "1.0.0"
        assert entry["components"][0]["type"] == component_type
        assert entry["components"][0]["required"] is True
        assert f"id: {verifier_id}" in config
        assert f"required: {'true' if required else 'false'}" in config


def test_contracts_use_canonical_sections_and_boundaries() -> None:
    headings = [
        "## Verification target",
        "## Inputs and evidence",
        "## Execution",
        "## Output and verdicts",
        "## Failure and boundaries",
    ]
    for verifier_id, (directory, _required, _component_type) in EXPECTED.items():
        text = (VERIFIERS / directory / "VERIFIER.md").read_text(encoding="utf-8")
        assert [line for line in text.splitlines() if line.startswith("## ")] == headings
        assert "unchecked" in text and "uncertain" in text
        assert "pass" in text and "fail" in text
        if verifier_id != "bensz.video.master-conformance":
            assert "run_id" in text and "attempt_id" in text


def test_semantic_packs_require_evidence_and_have_no_script_entrypoint() -> None:
    index = json.loads((VERIFIERS / "index.json").read_text(encoding="utf-8"))
    for entry in index["entries"]:
        if entry["id"] == "bensz.video.master-conformance":
            continue
        assert entry["mode"] == "prompt"
        assert entry["assurance_tier"] == "llm_judge"
        assert entry["evidence_requirements"]
        component = entry["components"][0]
        assert component["type"] == "agent"
        assert "entrypoint" not in component
        assert component["side_effects"] == "none"
