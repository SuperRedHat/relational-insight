"""Structural sanity tests: repo skeleton matches architecture §2.

Checks that shared files, prompts, knowledge cards, and the _example person
all exist as described in docs/ARCHITECTURE.md.
"""

from __future__ import annotations

from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent


# ---------------------------------------------------------------------------
# Shared files and prompts
# ---------------------------------------------------------------------------

SHARED_REQUIRED_FILES = [
    "shared/signal_taxonomy.md",
    "shared/boundary_rules.md",
    "shared/knowledge/registry.yml",
    "shared/knowledge/references.yml",
]

SHARED_REQUIRED_PROMPTS = [
    "shared/prompts/analyze_new_input.md",
    "shared/prompts/update_model.md",
    "shared/prompts/reply_strategy.md",
    "shared/prompts/boundary_check.md",
    "shared/prompts/evidence_audit.md",
    "shared/prompts/resume_context.md",
]

SHARED_THEORY_CARDS = [
    "shared/knowledge/theory_cards/attachment.md",
    "shared/knowledge/theory_cards/triangular_love.md",
    "shared/knowledge/theory_cards/investment_model.md",
    "shared/knowledge/theory_cards/intimacy_process.md",
    "shared/knowledge/theory_cards/breakup_recovery.md",
    "shared/knowledge/theory_cards/rejection_sensitivity.md",
]


@pytest.mark.parametrize("rel", SHARED_REQUIRED_FILES)
def test_shared_required_file_exists(rel: str) -> None:
    path = REPO_ROOT / rel
    assert path.exists(), f"missing: {rel}"
    assert path.is_file(), f"not a file: {rel}"
    assert path.stat().st_size > 0, f"empty file: {rel}"


@pytest.mark.parametrize("rel", SHARED_REQUIRED_PROMPTS)
def test_shared_required_prompt_exists(rel: str) -> None:
    path = REPO_ROOT / rel
    assert path.exists(), f"missing prompt: {rel}"
    assert path.is_file(), f"not a file: {rel}"
    assert path.stat().st_size > 0, f"empty prompt: {rel}"


@pytest.mark.parametrize("rel", SHARED_THEORY_CARDS)
def test_theory_card_exists(rel: str) -> None:
    path = REPO_ROOT / rel
    assert path.exists(), f"missing theory card: {rel}"
    assert path.is_file(), f"not a file: {rel}"
    assert path.stat().st_size > 0, f"empty theory card: {rel}"


# ---------------------------------------------------------------------------
# _example person
# ---------------------------------------------------------------------------

EXAMPLE_REQUIRED_FILES = [
    "people/_example/profile.yml",
    "people/_example/state.md",
    "people/_example/hypotheses.yml",
    "people/_example/timeline.md",
]


@pytest.mark.parametrize("rel", EXAMPLE_REQUIRED_FILES)
def test_example_person_file_exists(rel: str) -> None:
    path = REPO_ROOT / rel
    assert path.exists(), f"missing _example file: {rel}"
    assert path.is_file(), f"not a file: {rel}"
    assert path.stat().st_size > 0, f"empty file: {rel}"


def test_example_profile_has_required_keys() -> None:
    """_example/profile.yml must satisfy the §3 schema."""
    import yaml

    path = REPO_ROOT / "people" / "_example" / "profile.yml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))

    required_keys = [
        "subject_id",
        "alias",
        "status",
        "relationship_type",
        "analysis_goal",
        "subject",
        "user",
        "knowledge_base_version",
    ]
    for key in required_keys:
        assert key in data, f"_example/profile.yml missing key: {key}"


def test_example_hypotheses_valid() -> None:
    """_example/hypotheses.yml must have >=2 hypotheses, each with 9 fields."""
    import yaml

    path = REPO_ROOT / "people" / "_example" / "hypotheses.yml"
    data = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert "hypotheses" in data, "hypotheses.yml missing top-level 'hypotheses' key"
    hyps = data["hypotheses"]
    assert isinstance(hyps, list) and len(hyps) >= 2, (
        f"_example should have >=2 hypotheses, found {len(hyps)}"
    )

    required_fields = [
        "id", "claim", "confidence", "status",
        "supporting_evidence", "counter_evidence",
        "risk_if_wrong", "next_observation", "recommended_action",
    ]
    for h in hyps:
        for field in required_fields:
            assert field in h, f"hypothesis '{h.get('id')}' missing field '{field}'"
        conf = h["confidence"]
        assert isinstance(conf, (int, float)) and 0.0 <= conf <= 1.0, (
            f"hypothesis '{h.get('id')}' confidence={conf!r} not in [0,1]"
        )
        assert isinstance(h["supporting_evidence"], list), (
            f"hypothesis '{h.get('id')}' supporting_evidence must be a list"
        )
        assert isinstance(h["counter_evidence"], list), (
            f"hypothesis '{h.get('id')}' counter_evidence must be a list"
        )


# ---------------------------------------------------------------------------
# Root files
# ---------------------------------------------------------------------------

ROOT_REQUIRED_FILES = [
    "registry.yml",
    "README.md",
    "tools/prepare_context.py",
    "tools/validate_model_files.py",
]


@pytest.mark.parametrize("rel", ROOT_REQUIRED_FILES)
def test_root_required_file_exists(rel: str) -> None:
    path = REPO_ROOT / rel
    assert path.exists(), f"missing: {rel}"
    assert path.is_file(), f"not a file: {rel}"
    assert path.stat().st_size > 0, f"empty file: {rel}"


def test_no_backend_runtime_dependencies() -> None:
    """Architecture §1: no backend service dependencies may be declared."""
    forbidden_markers = ["fastapi", "django", "flask", "tornado", "uvicorn", "gunicorn"]
    candidates = ["requirements.txt", "pyproject.toml", "setup.py", "Pipfile"]
    for name in candidates:
        path = REPO_ROOT / name
        if not path.exists():
            continue
        content = path.read_text(encoding="utf-8").lower()
        for marker in forbidden_markers:
            assert marker not in content, (
                f"{name} declares backend framework '{marker}', violating architecture §1"
            )
