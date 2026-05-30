"""Prepare standardized context packs from raw chat inputs.

按需运行的本地上下文准备脚本。支持微信导出 JSON 与复制粘贴的文本输入，
产出 `people/<alias>/data/processed/context_packs/<pack-id>.yml` 标准上下文包，
供 LLM 后续分析使用。

不启动后端、不监听目录、不调用外部 API。

Usage:
    python tools/prepare_context.py --person alice --input people/alice/data/raw/json/chat.json
    python tools/prepare_context.py --person alice --input people/alice/data/raw/text/notes.md --pack-id 2026-05-28-001
    python tools/prepare_context.py --person alice --input <path> --output <path> --summarize --max-content-length 200

Speaker enum:
    subject  — the person being analysed (replaces old "her")
    user     — the person running the analysis
    unknown  — unrecognised speaker
"""

from __future__ import annotations

import argparse
import datetime as _dt
import json
import re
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

# Make Chinese stderr render correctly on Windows consoles.
for stream_name in ("stdout", "stderr"):
    stream = getattr(sys, stream_name, None)
    reconfigure = getattr(stream, "reconfigure", None)
    if callable(reconfigure):
        try:
            reconfigure(encoding="utf-8")
        except (ValueError, OSError):  # pragma: no cover
            pass


# ---------------------------------------------------------------------------
# WeChat export direction → context-pack speaker (generic fallback)
# ---------------------------------------------------------------------------

_DIRECTION_TO_SPEAKER_GENERIC = {
    "contact": "subject",
    "me": "user",
}

# WeChat export non-text type → content tag (to avoid carrying media payload)
_NONTEXT_TYPE_TAG = {
    "图片": "[图片]",
    "表情": "[表情]",
    "通话": "[通话]",
    "系统": "[系统消息]",
    "链接/文件": "[链接/文件]",
}

# Pattern for "时间 + 说话人:" or "说话人 (时间):" header lines in pasted text.
# Examples accepted:
#   2026-05-27 18:45 subject: 内容
#   2026-05-27 18:45 user: 内容
#   18:45 我: 内容
_TEXT_HEADER_RE = re.compile(
    r"^\s*(?:(?P<date>\d{4}-\d{2}-\d{2}\s+)?(?P<time>\d{1,2}:\d{2}))?\s*"
    r"(?P<speaker>她|他|我|user|me|her|him|subject|[A-Za-z0-9_\-]+)\s*[:：]\s*(?P<rest>.*)$"
)

# Default text-adapter speaker normalisation (no real names; person-agnostic).
# profile.yml may supplement / override this via the _load_profile_speaker_map helper.
_SPEAKER_NORMALIZE_DEFAULT = {
    "她": "subject",
    "他": "subject",
    "subject": "subject",
    "her": "subject",
    "him": "subject",
    "我": "user",
    "user": "user",
    "me": "user",
}

DEFAULT_MAX_CONTENT_LENGTH = 280


# ---------------------------------------------------------------------------
# Profile helpers
# ---------------------------------------------------------------------------


def _load_profile(profile_path: Path) -> dict | None:
    """Load a profile.yml if it exists and is valid YAML. Returns None on failure."""
    if not profile_path.exists():
        return None
    try:
        with profile_path.open("r", encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except Exception:  # pragma: no cover — corrupt YAML is unusual in practice
        return None


def _direction_map_from_profile(profile: dict | None) -> dict[str, str]:
    """Return direction→speaker map, informed by profile if available.

    We always use the neutral speaker enum (subject/user/unknown), but the
    profile tells us which direction maps to which role (default: contact →
    subject, me → user).
    """
    # The architecture always uses contact→subject, me→user direction semantics.
    # Profile can define custom directions if needed in the future, but for now
    # the generic mapping is correct for all profiles.
    return dict(_DIRECTION_TO_SPEAKER_GENERIC)


def _speaker_normalize_map(profile: dict | None) -> dict[str, str]:
    """Return the speaker normalisation map for the text adapter.

    Starts from the default map and does NOT add real names; profile is used
    only for programmatic validation (e.g. checking alias), not to inject PII.
    """
    return dict(_SPEAKER_NORMALIZE_DEFAULT)


# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------


def build_context_pack(
    input_path: Path,
    pack_id: str | None = None,
    summarize: bool = False,
    max_content_length: int = DEFAULT_MAX_CONTENT_LENGTH,
    now: _dt.datetime | None = None,
    profile: dict | None = None,
) -> dict:
    """Build a context-pack dict from a single input file.

    Returns the dict; caller is responsible for writing it out.

    Args:
        input_path: Path to the raw input file (.json or .md/.txt).
        pack_id: Override the context_pack_id (default: YYYY-MM-DD-001).
        summarize: Truncate long messages with a redaction marker.
        max_content_length: Max characters per event content when summarizing.
        now: Override the current datetime (for testing).
        profile: Parsed profile.yml dict for the subject (optional).
    """
    input_path = Path(input_path)
    if not input_path.exists():
        raise FileNotFoundError(input_path)

    pack_id = pack_id or _default_pack_id(now=now)
    now = now or _dt.datetime.now(_dt.timezone.utc)

    direction_map = _direction_map_from_profile(profile)
    normalize_map = _speaker_normalize_map(profile)

    suffix = input_path.suffix.lower()
    if suffix == ".json":
        source_type = "json"
        events = _events_from_wechat_json(
            input_path,
            summarize=summarize,
            max_content_length=max_content_length,
            direction_map=direction_map,
        )
    elif suffix in (".md", ".markdown", ".txt"):
        source_type = "text"
        events = _events_from_text(
            input_path,
            summarize=summarize,
            max_content_length=max_content_length,
            normalize_map=normalize_map,
        )
    else:
        raise ValueError(f"Unsupported input format: {suffix}")

    return {
        "context_pack_id": pack_id,
        "created_at": now.isoformat(),
        "sources": [
            {
                "path": str(input_path.as_posix()),
                "type": source_type,
                "confidence": 1.0 if source_type == "json" else 0.85,
            }
        ],
        "events": events,
        "event_count": len(events),
    }


# ---------------------------------------------------------------------------
# WeChat JSON adapter
# ---------------------------------------------------------------------------


def _events_from_wechat_json(
    path: Path,
    *,
    summarize: bool,
    max_content_length: int,
    direction_map: dict[str, str],
) -> list[dict]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    messages = data.get("messages", []) if isinstance(data, dict) else data

    events: list[dict] = []
    for i, m in enumerate(messages, start=1):
        if not isinstance(m, dict):
            continue
        evt_id = f"evt_{i:04d}"
        speaker = direction_map.get(m.get("direction", ""), "unknown")
        time_str = m.get("time") or "unknown"
        msg_type = m.get("type") or "unknown"
        content = m.get("content", "")

        if msg_type in _NONTEXT_TYPE_TAG:
            content_out = _NONTEXT_TYPE_TAG[msg_type]
            uncertainty = None
            if msg_type in ("图片", "链接/文件"):
                uncertainty = "媒体内容未在上下文包中保留；如需分析需用户单独转写或视觉读取。"
        else:
            content_out, uncertainty = _maybe_summarize(
                content, summarize=summarize, max_content_length=max_content_length
            )

        events.append(
            {
                "id": evt_id,
                "time": time_str,
                "speaker": speaker,
                "source_type": "json",
                "msg_type": msg_type,
                "content": content_out,
                "confidence": 1.0,
                "uncertainty": uncertainty,
                "user_note": None,
            }
        )
    return events


# ---------------------------------------------------------------------------
# Text adapter
# ---------------------------------------------------------------------------


def _events_from_text(
    path: Path,
    *,
    summarize: bool,
    max_content_length: int,
    normalize_map: dict[str, str],
) -> list[dict]:
    """Parse a Markdown/text file into events.

    Lines matching `_TEXT_HEADER_RE` start a new event. Lines that follow
    without a new header are appended to the current event's content.
    Unparseable lines before any header become a single "unknown" event so we
    never silently drop content.
    """
    raw = path.read_text(encoding="utf-8")
    lines = raw.splitlines()

    events: list[dict] = []
    current: dict | None = None
    preamble: list[str] = []

    def flush_current() -> None:
        if current is None:
            return
        content = "\n".join(current["_buffer"]).strip()
        out, uncertainty = _maybe_summarize(
            content, summarize=summarize, max_content_length=max_content_length
        )
        if uncertainty is None and current.get("_header_uncertainty"):
            uncertainty = current["_header_uncertainty"]
        events.append(
            {
                "id": f"evt_{len(events) + 1:04d}",
                "time": current["time"],
                "speaker": current["speaker"],
                "source_type": "text",
                "msg_type": "文本",
                "content": out,
                "confidence": current["confidence"],
                "uncertainty": uncertainty,
                "user_note": None,
            }
        )

    for line in lines:
        m = _TEXT_HEADER_RE.match(line)
        if m and m.group("speaker"):
            # Flush previous event
            if current is not None:
                flush_current()
            elif preamble:
                # Preamble → single unknown event so we don't silently drop content
                pre = "\n".join(preamble).strip()
                if pre:
                    pre_out, _ = _maybe_summarize(
                        pre, summarize=summarize, max_content_length=max_content_length
                    )
                    events.append(
                        {
                            "id": f"evt_{len(events) + 1:04d}",
                            "time": "unknown",
                            "speaker": "unknown",
                            "source_type": "text",
                            "msg_type": "文本",
                            "content": pre_out,
                            "confidence": 0.5,
                            "uncertainty": "preamble before any speaker header; speaker/time unconfirmed",
                            "user_note": None,
                        }
                    )
                preamble = []

            date = (m.group("date") or "").strip() or None
            time = (m.group("time") or "").strip() or None
            time_combined = "unknown"
            header_uncertainty = None
            if date and time:
                time_combined = f"{date} {time}"
            elif time and not date:
                time_combined = time
                header_uncertainty = "时间仅有 HH:MM，日期由用户上下文推断"
            elif not time:
                header_uncertainty = "时间未提供"

            speaker_raw = m.group("speaker") or "unknown"
            # Try direct lookup (case-insensitive for ASCII tokens)
            lookup_key = speaker_raw.lower() if speaker_raw.isascii() else speaker_raw
            speaker = normalize_map.get(lookup_key, normalize_map.get(speaker_raw, "unknown"))
            if speaker == "unknown":
                header_uncertainty = (header_uncertainty or "") + (
                    "; speaker '{}' not in normalize table".format(speaker_raw)
                )

            current = {
                "time": time_combined,
                "speaker": speaker,
                "confidence": 0.9 if speaker != "unknown" and time_combined != "unknown" else 0.6,
                "_buffer": [],
                "_header_uncertainty": header_uncertainty,
            }
            first_content = (m.group("rest") or "").strip()
            if first_content:
                current["_buffer"].append(first_content)
        else:
            if current is None:
                preamble.append(line)
            else:
                if line.strip():
                    current["_buffer"].append(line.rstrip())

    if current is not None:
        flush_current()
    elif preamble:
        pre = "\n".join(preamble).strip()
        if pre:
            pre_out, _ = _maybe_summarize(
                pre, summarize=summarize, max_content_length=max_content_length
            )
            events.append(
                {
                    "id": "evt_0001",
                    "time": "unknown",
                    "speaker": "unknown",
                    "source_type": "text",
                    "msg_type": "文本",
                    "content": pre_out,
                    "confidence": 0.5,
                    "uncertainty": "无说话人 / 时间表头；整段视为 unknown",
                    "user_note": None,
                }
            )

    return events


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _maybe_summarize(
    content: str, *, summarize: bool, max_content_length: int
) -> tuple[str, str | None]:
    """Optionally truncate `content` for privacy. Returns (content, uncertainty)."""
    if not content:
        return "", None
    if summarize and len(content) > max_content_length:
        head = content[: max_content_length // 2]
        tail = content[-max_content_length // 4 :]
        truncated = f"{head} … [TRUNCATED {len(content) - max_content_length} chars] … {tail}"
        return (
            truncated,
            f"原文长度 {len(content)} 字符，已按 max_content_length={max_content_length} 截断",
        )
    return content, None


def _default_pack_id(now: _dt.datetime | None = None) -> str:
    now = now or _dt.datetime.now()
    return now.strftime("%Y-%m-%d-001")


def _default_output_path(person: str, pack_id: str, repo_root: Path | None = None) -> Path:
    """Return the default output path for a person's context pack.

    Default: people/<alias>/data/processed/context_packs/<pack-id>.yml
    relative to repo_root (or cwd if not given).
    """
    base = repo_root if repo_root is not None else Path(".")
    return base / "people" / person / "data" / "processed" / "context_packs" / f"{pack_id}.yml"


def write_pack(pack: dict, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as f:
        yaml.safe_dump(pack, f, allow_unicode=True, sort_keys=False)


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------


def _parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Convert WeChat JSON or pasted text into a standardized context pack.",
    )
    p.add_argument(
        "--person",
        required=True,
        help="Alias of the subject (directory name under people/).",
    )
    p.add_argument(
        "--input",
        required=True,
        help="Path to the raw input (.json or .md/.txt)",
    )
    p.add_argument(
        "--output",
        default=None,
        help="Output YAML path. Defaults to people/<alias>/data/processed/context_packs/<pack-id>.yml",
    )
    p.add_argument(
        "--pack-id",
        default=None,
        help="Override the context_pack_id (default: YYYY-MM-DD-001)",
    )
    p.add_argument(
        "--summarize",
        action="store_true",
        help="Truncate long messages with a redaction marker",
    )
    p.add_argument(
        "--max-content-length",
        type=int,
        default=DEFAULT_MAX_CONTENT_LENGTH,
        help="When --summarize is set, max characters per event content",
    )
    return p.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = _parse_args(argv)
    input_path = Path(args.input)
    pack_id = args.pack_id or _default_pack_id()

    # Determine repo root: the directory two levels above this script.
    repo_root = Path(__file__).resolve().parent.parent

    # Load profile for the person if available.
    profile_path = repo_root / "people" / args.person / "profile.yml"
    profile = _load_profile(profile_path)

    if args.output:
        output_path = Path(args.output)
    else:
        output_path = _default_output_path(args.person, pack_id, repo_root=repo_root)

    try:
        pack = build_context_pack(
            input_path,
            pack_id=pack_id,
            summarize=args.summarize,
            max_content_length=args.max_content_length,
            profile=profile,
        )
    except FileNotFoundError as exc:
        print(f"ERROR: input file not found: {exc}", file=sys.stderr)
        return 1
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except json.JSONDecodeError as exc:
        print(f"ERROR: invalid JSON in {input_path}: {exc}", file=sys.stderr)
        return 1

    write_pack(pack, output_path)
    print(f"prepare_context: wrote {pack['event_count']} events to {output_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
