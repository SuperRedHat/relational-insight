"""Validator for the relational-insight multi-person knowledge base.

Checks:
  1. Shared required files exist and are non-empty.
  2. Shared prompts directory contains all required prompt files.
  3. Shared knowledge registry is internally consistent (each listed card file
     exists; each card has the required frontmatter; every source key cited in
     a card exists in references.yml).
  4. Root registry.yml is loadable.
  5. For every directory under people/* (including _example):
       - profile.yml, state.md, hypotheses.yml, timeline.md exist and are non-empty.
       - profile.yml has the required schema keys.
       - hypotheses.yml: each hypothesis has the 9 required fields, confidence is
         a float in [0.0, 1.0], supporting_evidence and counter_evidence are lists.

Exit codes:
    0 - all checks passed  → prints "validate: OK"
    1 - one or more checks failed  → details printed to stderr
"""

from __future__ import annotations

import sys
from pathlib import Path

try:
    import yaml
except ImportError:  # pragma: no cover
    print(
        "ERROR: PyYAML is required. Install with: pip install pyyaml",
        file=sys.stderr,
    )
    sys.exit(2)

# Make Chinese error messages render correctly on Windows consoles whose
# default code page is cp936 / GBK.
for stream_name in ("stdout", "stderr"):
    stream = getattr(sys, stream_name, None)
    reconfigure = getattr(stream, "reconfigure", None)
    if callable(reconfigure):
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):  # pragma: no cover
            pass

REPO_ROOT = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Shared file requirements
# ---------------------------------------------------------------------------

SHARED_REQUIRED_FILES = [
    "shared/signal_taxonomy.md",
    "shared/boundary_rules.md",
    "shared/knowledge/registry.yml",
    "shared/knowledge/references.yml",
]

SHARED_REQUIRED_PROMPTS = [
    "analyze_new_input",
    "update_model",
    "reply_strategy",
    "boundary_check",
    "evidence_audit",
    "resume_context",
]

# ---------------------------------------------------------------------------
# Per-person required files
# ---------------------------------------------------------------------------

PERSON_REQUIRED_FILES = [
    "profile.yml",
    "state.md",
    "hypotheses.yml",
    "timeline.md",
]

# ---------------------------------------------------------------------------
# profile.yml required keys (architecture §3)
# ---------------------------------------------------------------------------

PROFILE_REQUIRED_KEYS = [
    "subject_id",
    "alias",
    "status",
    "relationship_type",
    "analysis_goal",
    "subject",
    "user",
    "knowledge_base_version",
]

# ---------------------------------------------------------------------------
# hypotheses.yml: each hypothesis must have these 9 fields
# ---------------------------------------------------------------------------

HYPOTHESIS_REQUIRED_FIELDS = [
    "id",
    "claim",
    "confidence",
    "status",
    "supporting_evidence",
    "counter_evidence",
    "risk_if_wrong",
    "next_observation",
    "recommended_action",
]

# ---------------------------------------------------------------------------
# Knowledge card frontmatter required keys
# ---------------------------------------------------------------------------

CARD_FRONTMATTER_REQUIRED = ["id", "version", "sources"]


# ---------------------------------------------------------------------------
# Low-level helpers
# ---------------------------------------------------------------------------


def _rel(path: Path) -> str:
    try:
        return str(path.relative_to(REPO_ROOT))
    except ValueError:
        return str(path)


def _load_yaml(path: Path) -> tuple[object, str | None]:
    """Load YAML from path. Returns (data, error_msg). error_msg is None on success."""
    try:
        with path.open("r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        return data, None
    except yaml.YAMLError as exc:
        return None, f"invalid YAML in {_rel(path)}: {exc}"


def _parse_frontmatter(path: Path) -> tuple[dict | None, str | None]:
    """Extract YAML frontmatter delimited by '---' from a Markdown file.

    Returns (frontmatter_dict, error_msg).  error_msg is None on success.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        return None, f"cannot read {_rel(path)}: {exc}"

    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return None, f"{_rel(path)}: no YAML frontmatter found (first line must be '---')"

    end = None
    for i, line in enumerate(lines[1:], start=1):
        if line.strip() == "---":
            end = i
            break

    if end is None:
        return None, f"{_rel(path)}: unclosed YAML frontmatter (missing closing '---')"

    fm_text = "\n".join(lines[1:end])
    try:
        fm = yaml.safe_load(fm_text) or {}
    except yaml.YAMLError as exc:
        return None, f"{_rel(path)}: invalid frontmatter YAML: {exc}"

    if not isinstance(fm, dict):
        return None, f"{_rel(path)}: frontmatter must be a YAML mapping"

    return fm, None


def check_file_exists_nonempty(rel_path: str) -> list[str]:
    path = REPO_ROOT / rel_path
    if not path.exists():
        return [f"missing file: {rel_path}"]
    if not path.is_file():
        return [f"not a file: {rel_path}"]
    if path.stat().st_size == 0:
        return [f"empty file: {rel_path}"]
    return []


# ---------------------------------------------------------------------------
# Shared checks
# ---------------------------------------------------------------------------


def check_shared_files() -> list[str]:
    errors: list[str] = []
    for rel in SHARED_REQUIRED_FILES:
        errors.extend(check_file_exists_nonempty(rel))
    return errors


def check_shared_prompts() -> list[str]:
    errors: list[str] = []
    prompts_dir = REPO_ROOT / "shared" / "prompts"
    if not prompts_dir.is_dir():
        return [f"missing directory: shared/prompts"]
    for name in SHARED_REQUIRED_PROMPTS:
        # Accept .md extension (the standard in this repo)
        candidate = prompts_dir / f"{name}.md"
        rel = f"shared/prompts/{name}.md"
        if not candidate.exists():
            errors.append(f"missing prompt file: {rel}")
        elif candidate.stat().st_size == 0:
            errors.append(f"empty prompt file: {rel}")
    return errors


def check_knowledge_registry() -> list[str]:
    """Validate shared/knowledge/registry.yml and each listed card."""
    errors: list[str] = []
    registry_path = REPO_ROOT / "shared" / "knowledge" / "registry.yml"
    if not registry_path.exists():
        return []  # already reported by check_shared_files

    data, err = _load_yaml(registry_path)
    if err:
        return [err]
    if not isinstance(data, dict):
        return [f"shared/knowledge/registry.yml: expected a YAML mapping at top level"]

    # Load references.yml for citation key validation
    references_path = REPO_ROOT / "shared" / "knowledge" / "references.yml"
    refs_data: dict = {}
    if references_path.exists():
        rd, rerr = _load_yaml(references_path)
        if rerr:
            errors.append(rerr)
        elif isinstance(rd, dict):
            refs_data = rd

    cards = data.get("cards")
    if cards is None:
        return errors  # nothing to validate

    if not isinstance(cards, list):
        errors.append("shared/knowledge/registry.yml: 'cards' must be a list")
        return errors

    for entry in cards:
        if not isinstance(entry, dict):
            errors.append(f"shared/knowledge/registry.yml: card entry must be a mapping, got {entry!r}")
            continue

        card_file = entry.get("file")
        if not card_file:
            errors.append(
                f"shared/knowledge/registry.yml: card entry missing 'file' key: {entry!r}"
            )
            continue

        card_path = REPO_ROOT / "shared" / "knowledge" / card_file
        rel_card = f"shared/knowledge/{card_file}"
        if not card_path.exists():
            errors.append(f"missing card file: {rel_card} (listed in registry)")
            continue
        if card_path.stat().st_size == 0:
            errors.append(f"empty card file: {rel_card}")
            continue

        # Validate frontmatter
        fm, fm_err = _parse_frontmatter(card_path)
        if fm_err:
            errors.append(fm_err)
            continue

        for key in CARD_FRONTMATTER_REQUIRED:
            if key not in fm:
                errors.append(f"{rel_card}: frontmatter missing key '{key}'")

        # Validate citation keys
        sources = fm.get("sources")
        if sources is not None:
            if not isinstance(sources, list):
                errors.append(f"{rel_card}: frontmatter 'sources' must be a list")
            elif refs_data:
                for key in sources:
                    if key not in refs_data:
                        errors.append(
                            f"{rel_card}: source key '{key}' not found in shared/knowledge/references.yml"
                        )

    return errors


def check_root_registry() -> list[str]:
    """Check that registry.yml at repo root is loadable."""
    path = REPO_ROOT / "registry.yml"
    if not path.exists():
        return [f"missing file: registry.yml"]
    data, err = _load_yaml(path)
    if err:
        return [err]
    if not isinstance(data, dict):
        return ["registry.yml: expected a YAML mapping at top level"]
    return []


# ---------------------------------------------------------------------------
# Per-person checks
# ---------------------------------------------------------------------------


def check_person_dir(person_dir: Path) -> list[str]:
    """Run all checks for a single people/<alias>/ directory."""
    errors: list[str] = []
    alias = person_dir.name
    prefix = f"people/{alias}"

    # Required files present and non-empty
    for fname in PERSON_REQUIRED_FILES:
        rel = f"{prefix}/{fname}"
        errors.extend(check_file_exists_nonempty(rel))

    # profile.yml schema
    profile_path = person_dir / "profile.yml"
    if profile_path.exists() and profile_path.stat().st_size > 0:
        errors.extend(_check_profile_yml(profile_path, alias))

    # hypotheses.yml structure
    hyp_path = person_dir / "hypotheses.yml"
    if hyp_path.exists() and hyp_path.stat().st_size > 0:
        errors.extend(_check_hypotheses_yml(hyp_path, alias))

    return errors


def _check_profile_yml(path: Path, alias: str) -> list[str]:
    errors: list[str] = []
    rel = f"people/{alias}/profile.yml"

    data, err = _load_yaml(path)
    if err:
        return [err]
    if data is None:
        return [f"{rel}: empty YAML document"]
    if not isinstance(data, dict):
        return [f"{rel}: top-level must be a YAML mapping"]

    missing = [k for k in PROFILE_REQUIRED_KEYS if k not in data]
    if missing:
        errors.append(f"{rel}: missing required keys: {', '.join(missing)}")

    return errors


def _check_hypotheses_yml(path: Path, alias: str) -> list[str]:
    errors: list[str] = []
    rel = f"people/{alias}/hypotheses.yml"

    data, err = _load_yaml(path)
    if err:
        return [err]
    if data is None:
        return [f"{rel}: empty YAML document"]
    if not isinstance(data, dict):
        return [f"{rel}: top-level must be a YAML mapping"]

    if "hypotheses" not in data:
        errors.append(f"{rel}: missing top-level key 'hypotheses'")
        return errors

    hyps = data["hypotheses"]
    if hyps is None:
        return errors  # empty list is OK structurally
    if not isinstance(hyps, list):
        errors.append(f"{rel}: 'hypotheses' must be a list (got {type(hyps).__name__})")
        return errors

    for idx, h in enumerate(hyps):
        if not isinstance(h, dict):
            errors.append(f"{rel}: hypotheses[{idx}] must be a mapping")
            continue

        h_id = h.get("id", f"index-{idx}")

        # 9 required fields
        missing_fields = [f for f in HYPOTHESIS_REQUIRED_FIELDS if f not in h]
        if missing_fields:
            errors.append(
                f"{rel}: hypothesis '{h_id}' missing fields: {', '.join(missing_fields)}"
            )

        # confidence must be a number in [0.0, 1.0]
        conf = h.get("confidence")
        if conf is not None and not (isinstance(conf, (int, float)) and 0.0 <= conf <= 1.0):
            errors.append(
                f"{rel}: hypothesis '{h_id}' confidence must be a number in [0.0, 1.0], got {conf!r}"
            )

        # supporting_evidence and counter_evidence must be lists
        for list_field in ("supporting_evidence", "counter_evidence"):
            v = h.get(list_field)
            if v is not None and not isinstance(v, list):
                errors.append(
                    f"{rel}: hypothesis '{h_id}' field '{list_field}' must be a list "
                    f"(got {type(v).__name__})"
                )

    return errors


def check_all_people() -> list[str]:
    """Iterate people/* and validate each subdirectory."""
    errors: list[str] = []
    people_dir = REPO_ROOT / "people"
    if not people_dir.is_dir():
        return ["missing directory: people/"]

    for entry in sorted(people_dir.iterdir()):
        if not entry.is_dir():
            continue
        errors.extend(check_person_dir(entry))

    return errors


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------


def main() -> int:
    errors: list[str] = []

    errors.extend(check_shared_files())
    errors.extend(check_shared_prompts())
    errors.extend(check_knowledge_registry())
    errors.extend(check_root_registry())
    errors.extend(check_all_people())

    if errors:
        print("validate: FAIL", file=sys.stderr)
        for err in errors:
            print(f"  - {err}", file=sys.stderr)
        return 1

    print("validate: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
