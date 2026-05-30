"""Tests for tools/prepare_context.py — WeChat JSON and pasted-text adapters.

All fixtures are SYNTHETIC; no real person data is read or written.
"""

from __future__ import annotations

import importlib
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
TOOLS_DIR = REPO_ROOT / "tools"
FIXTURES_DIR = Path(__file__).resolve().parent / "fixtures"

for p in (REPO_ROOT, TOOLS_DIR):
    sp = str(p)
    if sp not in sys.path:
        sys.path.insert(0, sp)

prepare_context = importlib.import_module("prepare_context")


REQUIRED_EVENT_FIELDS = [
    "id",
    "time",
    "speaker",
    "source_type",
    "content",
    "confidence",
    "uncertainty",
]

# ---------------------------------------------------------------------------
# JSON adapter
# ---------------------------------------------------------------------------


def test_json_adapter_builds_pack():
    pack = prepare_context.build_context_pack(
        FIXTURES_DIR / "sample_wechat.json",
        pack_id="2026-05-20-test",
    )
    assert pack["context_pack_id"] == "2026-05-20-test"
    assert pack["event_count"] == 5
    assert len(pack["events"]) == 5
    assert pack["sources"][0]["type"] == "json"
    assert pack["sources"][0]["confidence"] == 1.0


def test_json_adapter_event_fields_complete():
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_wechat.json")
    for evt in pack["events"]:
        for field in REQUIRED_EVENT_FIELDS:
            assert field in evt, f"event {evt.get('id')} missing field {field}"


def test_json_adapter_direction_to_speaker():
    """contact → subject, me → user (generic direction map, no hardcoded real name)."""
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_wechat.json")
    speakers = [e["speaker"] for e in pack["events"]]
    # Fixture: contact, me, contact, me, contact → subject, user, subject, user, subject
    assert speakers == ["subject", "user", "subject", "user", "subject"]


def test_json_adapter_speaker_enum_uses_subject_not_her():
    """Speaker enum MUST be subject | user | unknown — 'her' must not appear."""
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_wechat.json")
    for evt in pack["events"]:
        assert evt["speaker"] != "her", (
            f"event {evt['id']}: speaker must be 'subject', not 'her'"
        )
        assert evt["speaker"] in ("subject", "user", "unknown"), (
            f"event {evt['id']}: unexpected speaker value '{evt['speaker']}'"
        )


def test_json_adapter_image_carries_tag_not_payload():
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_wechat.json")
    image_evt = pack["events"][2]
    emoji_evt = pack["events"][3]
    assert image_evt["msg_type"] == "图片"
    assert image_evt["content"] == "[图片]"
    assert image_evt["uncertainty"] is not None  # explicit uncertainty for media
    assert emoji_evt["msg_type"] == "表情"
    assert emoji_evt["content"] == "[表情]"


def test_json_adapter_summarize_truncates_long_content():
    pack = prepare_context.build_context_pack(
        FIXTURES_DIR / "sample_wechat.json",
        summarize=True,
        max_content_length=80,
    )
    long_evt = pack["events"][4]  # 5th message is the long synthetic one
    assert long_evt["msg_type"] == "文本"
    assert "[TRUNCATED" in long_evt["content"]
    assert long_evt["uncertainty"] is not None
    assert "截断" in long_evt["uncertainty"]


def test_json_adapter_no_summarize_preserves_content():
    pack = prepare_context.build_context_pack(
        FIXTURES_DIR / "sample_wechat.json", summarize=False
    )
    long_evt = pack["events"][4]
    assert "[TRUNCATED" not in long_evt["content"]
    assert len(long_evt["content"]) > 280


# ---------------------------------------------------------------------------
# Text adapter
# ---------------------------------------------------------------------------


def test_text_adapter_builds_pack():
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_chat.md")
    assert pack["sources"][0]["type"] == "text"
    assert pack["sources"][0]["confidence"] == 0.85
    assert pack["event_count"] >= 4


def test_text_adapter_event_fields_complete():
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_chat.md")
    for evt in pack["events"]:
        for field in REQUIRED_EVENT_FIELDS:
            assert field in evt, f"event {evt.get('id')} missing field {field}"


def test_text_adapter_speaker_normalization():
    """subject/user tokens map correctly; unrecognised tokens become unknown."""
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_chat.md")
    speakers = [e["speaker"] for e in pack["events"]]
    assert "subject" in speakers
    assert "user" in speakers
    # "unknown_speaker" should normalize to unknown
    assert "unknown" in speakers


def test_text_adapter_speaker_enum_no_her():
    """'her' must never appear as a speaker value in text adapter output."""
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_chat.md")
    for evt in pack["events"]:
        assert evt["speaker"] != "her", (
            f"event {evt['id']}: speaker must not be 'her' (use 'subject')"
        )


def test_text_adapter_her_token_maps_to_subject():
    """Chinese pronoun 她 and token 'her' must map to 'subject'."""
    import tempfile, os

    content = "2026-05-20 09:00 她: 你好。\n2026-05-20 09:01 her: hello.\n"
    with tempfile.NamedTemporaryFile(
        mode="w", suffix=".md", encoding="utf-8", delete=False
    ) as f:
        f.write(content)
        tmp = Path(f.name)
    try:
        pack = prepare_context.build_context_pack(tmp)
        speakers = [e["speaker"] for e in pack["events"]]
        assert all(s == "subject" for s in speakers), (
            f"她/her should map to 'subject', got {speakers}"
        )
    finally:
        tmp.unlink()


def test_text_adapter_marks_uncertainty_for_partial_time():
    """Lines with only HH:MM (no date) should carry uncertainty."""
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_chat.md")
    partial_time_evts = [
        e
        for e in pack["events"]
        if e["time"] and len(e["time"]) <= 5 and ":" in e["time"]
    ]
    assert partial_time_evts, "expected at least one partial-time event in fixture"
    for evt in partial_time_evts:
        assert evt["uncertainty"] is not None


def test_text_adapter_keeps_multiline_content_under_one_speaker():
    """Consecutive non-header lines after a speaker header belong to that event."""
    pack = prepare_context.build_context_pack(FIXTURES_DIR / "sample_chat.md")
    user_events = [
        e for e in pack["events"] if e["speaker"] == "user" and "还行" in e["content"]
    ]
    assert user_events, "expected to find the user:还行 event"
    assert "今天写了很多代码" in user_events[0]["content"], (
        "multiline continuation should be appended to the previous speaker's event"
    )


# ---------------------------------------------------------------------------
# --person output path
# ---------------------------------------------------------------------------


def test_default_output_path_contains_person_alias(tmp_path):
    """Default output path must be people/<alias>/data/processed/context_packs/<id>.yml."""
    path = prepare_context._default_output_path(
        person="alice", pack_id="2026-05-20-001", repo_root=tmp_path
    )
    parts = path.parts
    assert "alice" in parts
    assert "people" in parts
    assert path.name == "2026-05-20-001.yml"
    assert "context_packs" in parts


def test_cli_person_arg_sets_output_path(tmp_path):
    """Running CLI with --person writes to people/<alias>/data/processed/context_packs/."""
    fixture = tmp_path / "sample.json"
    fixture.write_text(
        (FIXTURES_DIR / "sample_wechat.json").read_text(encoding="utf-8"),
        encoding="utf-8",
    )
    # We must monkeypatch REPO_ROOT inside the module to point at tmp_path
    # so the default output lands in tmp_path/people/testperson/...
    import importlib

    mod = importlib.import_module("prepare_context")

    # Patch _default_output_path to use tmp_path as repo root
    original_fn = mod._default_output_path

    def patched(person, pack_id, repo_root=None):
        return original_fn(person, pack_id, repo_root=tmp_path)

    mod._default_output_path = patched
    try:
        rc = mod.main(["--person", "testperson", "--input", str(fixture), "--pack-id", "2026-05-20-cli"])
    finally:
        mod._default_output_path = original_fn

    assert rc == 0
    expected = (
        tmp_path / "people" / "testperson" / "data" / "processed" / "context_packs" / "2026-05-20-cli.yml"
    )
    assert expected.exists(), f"expected output at {expected}"


# ---------------------------------------------------------------------------
# Round-trip: write + reread
# ---------------------------------------------------------------------------


def test_write_pack_roundtrip(tmp_path):
    import yaml as _yaml

    pack = prepare_context.build_context_pack(
        FIXTURES_DIR / "sample_wechat.json",
        pack_id="2026-05-20-rt",
    )
    out = tmp_path / "pack.yml"
    prepare_context.write_pack(pack, out)
    assert out.exists()
    reloaded = _yaml.safe_load(out.read_text(encoding="utf-8"))
    assert reloaded["context_pack_id"] == "2026-05-20-rt"
    assert reloaded["event_count"] == pack["event_count"]
    assert len(reloaded["events"]) == len(pack["events"])


# ---------------------------------------------------------------------------
# CLI error handling
# ---------------------------------------------------------------------------


def test_cli_missing_person_arg_exits(capsys):
    """argparse exits with SystemExit(2) when --person is omitted."""
    with pytest.raises(SystemExit) as exc_info:
        prepare_context.main(["--input", "dummy.json"])
    assert exc_info.value.code != 0


def test_cli_unsupported_format_exits_with_error(tmp_path, capsys):
    bad = tmp_path / "input.xyz"
    bad.write_text("x", encoding="utf-8")
    rc = prepare_context.main(
        ["--person", "alice", "--input", str(bad), "--output", str(tmp_path / "out.yml")]
    )
    assert rc == 1
    captured = capsys.readouterr()
    assert "Unsupported input format" in captured.err


def test_cli_missing_input_exits_with_error(tmp_path, capsys):
    rc = prepare_context.main(
        ["--person", "alice", "--input", str(tmp_path / "missing.json")]
    )
    assert rc == 1
    captured = capsys.readouterr()
    assert "not found" in captured.err
