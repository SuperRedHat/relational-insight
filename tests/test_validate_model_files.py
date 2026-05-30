"""Tests for tools/validate_model_files.py — multi-person validator.

All fixtures are SYNTHETIC; no real person data is read or written.
Tests use tmp_path / monkeypatch to avoid touching the real repo files.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"

for p in (REPO_ROOT, TOOLS_DIR):
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

validate_mod = importlib.import_module("validate_model_files")


# ---------------------------------------------------------------------------
# Helpers to build synthetic person directories
# ---------------------------------------------------------------------------

VALID_PROFILE = {
    "subject_id": "SYN001",
    "alias": "syn_person",
    "status": "active",
    "relationship_type": "dating",
    "analysis_goal": "understand the situation",
    "subject": {"gender": "female"},
    "user": {"gender": "male"},
    "knowledge_base_version": 1,
}

VALID_HYPOTHESIS = {
    "id": "H001",
    "claim": "Subject is pulling back.",
    "confidence": 0.4,
    "status": "active",
    "supporting_evidence": ["evt_0001"],
    "counter_evidence": ["evt_0002"],
    "risk_if_wrong": "User may over-interpret.",
    "next_observation": "Wait 5 days.",
    "recommended_action": "Low pressure message.",
}

VALID_HYPOTHESES_DOC = {"hypotheses": [VALID_HYPOTHESIS]}


def _make_person_dir(base: Path, alias: str, *, profile=None, hypotheses=None) -> Path:
    """Create a minimal valid people/<alias>/ directory under base."""
    d = base / alias
    d.mkdir(parents=True, exist_ok=True)

    p = profile if profile is not None else VALID_PROFILE.copy()
    (d / "profile.yml").write_text(yaml.dump(p), encoding="utf-8")

    h = hypotheses if hypotheses is not None else VALID_HYPOTHESES_DOC.copy()
    (d / "hypotheses.yml").write_text(yaml.dump(h), encoding="utf-8")

    (d / "state.md").write_text("# State\n\nSynthetic state.", encoding="utf-8")
    (d / "timeline.md").write_text("# Timeline\n\nSynthetic timeline.", encoding="utf-8")

    return d


def _make_shared_dir(base: Path) -> None:
    """Create minimal valid shared/ structure under base."""
    (base / "shared").mkdir(parents=True, exist_ok=True)
    (base / "shared" / "signal_taxonomy.md").write_text(
        "# Signal Taxonomy\n\nSynthetic.", encoding="utf-8"
    )
    (base / "shared" / "boundary_rules.md").write_text(
        "# Boundary Rules\n\nSynthetic.", encoding="utf-8"
    )

    prompts_dir = base / "shared" / "prompts"
    prompts_dir.mkdir(parents=True, exist_ok=True)
    for name in validate_mod.SHARED_REQUIRED_PROMPTS:
        (prompts_dir / f"{name}.md").write_text(
            f"# {name}\n\nSynthetic prompt.", encoding="utf-8"
        )

    knowledge_dir = base / "shared" / "knowledge"
    knowledge_dir.mkdir(parents=True, exist_ok=True)

    # Minimal references.yml
    refs = {"ref_key_1": {"authors": "Author A", "year": 2000, "title": "Test Paper"}}
    (knowledge_dir / "references.yml").write_text(yaml.dump(refs), encoding="utf-8")

    # Minimal theory card
    theory_dir = knowledge_dir / "theory_cards"
    theory_dir.mkdir(parents=True, exist_ok=True)
    card_content = (
        "---\n"
        "id: test_card\n"
        "title: Test Card\n"
        "version: 1.0\n"
        "last_updated: 2026-05-30\n"
        "maturity: established\n"
        "applies_to_tags:\n"
        "  - proximity:test\n"
        "sources:\n"
        "  - ref_key_1\n"
        "---\n"
        "# Test Card\n\nSynthetic content.\n"
    )
    (theory_dir / "test_card.md").write_text(card_content, encoding="utf-8")

    # registry.yml listing the card
    registry = {
        "knowledge_base_version": 1,
        "cards": [
            {
                "id": "test_card",
                "file": "theory_cards/test_card.md",
                "version": "1.0",
                "maturity": "established",
            }
        ],
        "references_file": "references.yml",
    }
    (knowledge_dir / "registry.yml").write_text(yaml.dump(registry), encoding="utf-8")


def _make_root_registry(base: Path, aliases: list[str]) -> None:
    data = {
        "registry_version": 1,
        "people": [{"alias": a, "status": "active"} for a in aliases],
    }
    (base / "registry.yml").write_text(yaml.dump(data), encoding="utf-8")


# ---------------------------------------------------------------------------
# Test: valid synthetic person passes
# ---------------------------------------------------------------------------


def test_valid_synthetic_person_passes(tmp_path, monkeypatch):
    """A fully valid synthetic person directory must produce zero errors."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)
    _make_person_dir(tmp_path / "people", "syn_person")
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = (
        validate_mod.check_shared_files()
        + validate_mod.check_shared_prompts()
        + validate_mod.check_knowledge_registry()
        + validate_mod.check_root_registry()
        + validate_mod.check_all_people()
    )
    assert errors == [], f"unexpected errors for valid synthetic person: {errors}"


def test_main_returns_0_on_real_repo():
    """The validator must return 0 against the actual committed repo state."""
    rc = validate_mod.main()
    assert rc == 0, f"validate_mod.main() returned {rc}, expected 0"


# ---------------------------------------------------------------------------
# Test: missing profile field fails
# ---------------------------------------------------------------------------


def test_missing_profile_field_fails(tmp_path, monkeypatch):
    """A profile.yml missing a required key must produce an error."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)

    bad_profile = VALID_PROFILE.copy()
    del bad_profile["analysis_goal"]  # remove a required key
    _make_person_dir(tmp_path / "people", "syn_person", profile=bad_profile)
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("analysis_goal" in e for e in errors), (
        f"expected error about missing 'analysis_goal', got: {errors}"
    )


def test_missing_hypothesis_field_fails(tmp_path, monkeypatch):
    """A hypothesis missing a required field must produce an error."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)

    bad_hyp = VALID_HYPOTHESIS.copy()
    del bad_hyp["risk_if_wrong"]  # remove one of the 9 required fields
    _make_person_dir(
        tmp_path / "people",
        "syn_person",
        hypotheses={"hypotheses": [bad_hyp]},
    )
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("risk_if_wrong" in e for e in errors), (
        f"expected error about missing 'risk_if_wrong', got: {errors}"
    )


# ---------------------------------------------------------------------------
# Test: out-of-range confidence fails
# ---------------------------------------------------------------------------


def test_confidence_above_1_fails(tmp_path, monkeypatch):
    """confidence > 1.0 must be flagged."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)

    bad_hyp = VALID_HYPOTHESIS.copy()
    bad_hyp["confidence"] = 1.5
    _make_person_dir(
        tmp_path / "people",
        "syn_person",
        hypotheses={"hypotheses": [bad_hyp]},
    )
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("confidence" in e and "1.0" in e for e in errors), (
        f"expected confidence range error, got: {errors}"
    )


def test_confidence_negative_fails(tmp_path, monkeypatch):
    """confidence < 0 must be flagged."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)

    bad_hyp = VALID_HYPOTHESIS.copy()
    bad_hyp["confidence"] = -0.1
    _make_person_dir(
        tmp_path / "people",
        "syn_person",
        hypotheses={"hypotheses": [bad_hyp]},
    )
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("confidence" in e for e in errors), (
        f"expected confidence range error, got: {errors}"
    )


def test_confidence_string_fails(tmp_path, monkeypatch):
    """confidence as a string (e.g. 'high') must be flagged."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)

    bad_hyp = VALID_HYPOTHESIS.copy()
    bad_hyp["confidence"] = "high"
    _make_person_dir(
        tmp_path / "people",
        "syn_person",
        hypotheses={"hypotheses": [bad_hyp]},
    )
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("confidence" in e for e in errors), (
        f"expected confidence type error, got: {errors}"
    )


# ---------------------------------------------------------------------------
# Test: supporting_evidence / counter_evidence must be lists
# ---------------------------------------------------------------------------


def test_evidence_not_list_fails(tmp_path, monkeypatch):
    """supporting_evidence as a string must be flagged."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)

    bad_hyp = VALID_HYPOTHESIS.copy()
    bad_hyp["supporting_evidence"] = "evt_0001"  # string, not list
    _make_person_dir(
        tmp_path / "people",
        "syn_person",
        hypotheses={"hypotheses": [bad_hyp]},
    )
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("supporting_evidence" in e for e in errors), (
        f"expected evidence list error, got: {errors}"
    )


# ---------------------------------------------------------------------------
# Test: missing person file fails
# ---------------------------------------------------------------------------


def test_missing_state_md_fails(tmp_path, monkeypatch):
    """A person directory without state.md must produce a missing-file error."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)
    person_dir = _make_person_dir(tmp_path / "people", "syn_person")
    (person_dir / "state.md").unlink()
    _make_root_registry(tmp_path, ["syn_person"])

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_all_people()
    assert any("state.md" in e for e in errors), (
        f"expected missing state.md error, got: {errors}"
    )


# ---------------------------------------------------------------------------
# Test: knowledge registry citation key validation
# ---------------------------------------------------------------------------


def test_missing_citation_key_fails(tmp_path, monkeypatch):
    """A card referencing a non-existent citation key must be flagged."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)
    _make_person_dir(tmp_path / "people", "syn_person")
    _make_root_registry(tmp_path, ["syn_person"])

    # Add a card with a bad source key
    card_content = (
        "---\n"
        "id: bad_card\n"
        "title: Bad Card\n"
        "version: 1.0\n"
        "last_updated: 2026-05-30\n"
        "maturity: established\n"
        "applies_to_tags: []\n"
        "sources:\n"
        "  - nonexistent_ref_key\n"
        "---\n"
        "# Bad Card\n"
    )
    (tmp_path / "shared" / "knowledge" / "theory_cards" / "bad_card.md").write_text(
        card_content, encoding="utf-8"
    )

    # Update registry to include bad_card
    registry = {
        "knowledge_base_version": 1,
        "cards": [
            {"id": "test_card", "file": "theory_cards/test_card.md", "version": "1.0", "maturity": "established"},
            {"id": "bad_card", "file": "theory_cards/bad_card.md", "version": "1.0", "maturity": "established"},
        ],
        "references_file": "references.yml",
    }
    (tmp_path / "shared" / "knowledge" / "registry.yml").write_text(
        yaml.dump(registry), encoding="utf-8"
    )

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_knowledge_registry()
    assert any("nonexistent_ref_key" in e for e in errors), (
        f"expected missing citation error, got: {errors}"
    )


def test_missing_card_file_fails(tmp_path, monkeypatch):
    """A registry entry pointing to a non-existent card file must be flagged."""
    _make_shared_dir(tmp_path)
    (tmp_path / "people").mkdir(parents=True)
    _make_person_dir(tmp_path / "people", "syn_person")
    _make_root_registry(tmp_path, ["syn_person"])

    registry = {
        "knowledge_base_version": 1,
        "cards": [
            {
                "id": "ghost_card",
                "file": "theory_cards/ghost_card.md",
                "version": "1.0",
                "maturity": "established",
            }
        ],
    }
    (tmp_path / "shared" / "knowledge" / "registry.yml").write_text(
        yaml.dump(registry), encoding="utf-8"
    )

    monkeypatch.setattr(validate_mod, "REPO_ROOT", tmp_path)
    errors = validate_mod.check_knowledge_registry()
    assert any("ghost_card" in e for e in errors), (
        f"expected missing card file error, got: {errors}"
    )
