"""Parse and validate sf-scheduler task files.

A task file is markdown with a YAML frontmatter block followed by a free-text
instructions body. See docs/task-file-schema.md for the contract.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

import yaml

RUN_AT_FORMAT = "%Y-%m-%d %H:%M"
PROVIDERS = {"claude", "opencode", "agy"}
DEFAULT_PROVIDER = "claude"

_FRONTMATTER_RE = re.compile(r"^---\s*\n(.*?)\n---\s*\n?(.*)$", re.DOTALL)
_HOURS_RE = re.compile(r"^([01]\d|2[0-3]):([0-5]\d)-([01]\d|2[0-3]):([0-5]\d)$")


class TaskFileError(Exception):
    """Raised when a task file is missing, malformed, or fails validation."""


@dataclass(frozen=True)
class TaskSpec:
    title: str
    path: str
    instructions: str
    active: bool
    hours: str | None
    max_runs: int
    provider: str
    source: Path
    worktree: bool = False
    max_budget_usd: float | None = None
    run_at: datetime | None = None
    permission_mode: str | None = None
    auto: bool = False


def parse_task_file(path: Path) -> TaskSpec:
    """Parse and validate a task file into a TaskSpec.

    Raises:
        TaskFileError: if the file is missing, has no frontmatter, contains
            invalid YAML, or fails field validation.
    """
    try:
        text = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise TaskFileError(f"cannot read task file {path}: {exc}") from exc

    frontmatter, body = _split_frontmatter(path, text)

    try:
        data = yaml.safe_load(frontmatter) or {}
    except yaml.YAMLError as exc:
        raise TaskFileError(f"invalid YAML frontmatter in {path}: {exc}") from exc
    if not isinstance(data, dict):
        raise TaskFileError(f"frontmatter in {path} must be a mapping")

    return _validate(path, data, body.strip())


def _split_frontmatter(path: Path, text: str) -> tuple[str, str]:
    match = _FRONTMATTER_RE.match(text)
    if match is None:
        raise TaskFileError(f"{path} has no YAML frontmatter block")
    return match.group(1), match.group(2)


def _validate(path: Path, data: dict, body: str) -> TaskSpec:
    title = _require_str(path, data, "title")
    target_path = _require_str(path, data, "path")

    active = data.get("active", True)
    if not isinstance(active, bool):
        raise TaskFileError(f"{path}: active must be a boolean")

    worktree = data.get("worktree", False)
    if not isinstance(worktree, bool):
        raise TaskFileError(f"{path}: worktree must be a boolean, got {worktree!r}")

    hours = data.get("hours")
    if hours is not None:
        if not isinstance(hours, str) or _HOURS_RE.match(hours) is None:
            raise TaskFileError(
                f"{path}: hours must be 'HH:MM-HH:MM' 24h format, got {hours!r}"
            )

    max_runs = _opt_positive_int(path, data, "max-runs", default=1)
    run_at = _opt_run_at(path, data)
    permission_mode = _opt_permission_mode(path, data)

    provider = data.get("provider", DEFAULT_PROVIDER)
    if provider not in PROVIDERS:
        raise TaskFileError(
            f"{path}: provider must be one of {sorted(PROVIDERS)}, got {provider!r}"
        )

    max_budget_usd = _opt_budget(path, data, provider)
    auto = _opt_auto(path, data, provider)

    if not body:
        raise TaskFileError(f"{path}: instructions body is empty")

    return TaskSpec(
        title=title,
        path=target_path,
        instructions=body,
        active=active,
        hours=hours,
        max_runs=max_runs,
        provider=provider,
        source=path,
        worktree=worktree,
        max_budget_usd=max_budget_usd,
        run_at=run_at,
        permission_mode=permission_mode,
        auto=auto,
    )


def _require_str(path: Path, data: dict, key: str) -> str:
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise TaskFileError(f"{path}: missing or empty required field {key!r}")
    return value.strip()


def _opt_positive_int(path: Path, data: dict, key: str, *, default: int) -> int:
    if key not in data:
        return default
    return _as_positive_int(path, data[key], key)


def _opt_run_at(path: Path, data: dict) -> datetime | None:
    value = data.get("run-at")
    if value is None:
        return None
    if isinstance(value, datetime):  # YAML parsed an unquoted timestamp
        return value.replace(tzinfo=None)
    try:
        return datetime.strptime(str(value), RUN_AT_FORMAT)
    except ValueError:
        raise TaskFileError(
            f"{path}: run-at must be 'YYYY-MM-DD HH:MM' local time, got {value!r}"
        ) from None


def _opt_permission_mode(path: Path, data: dict) -> str | None:
    value = data.get("permission-mode")
    if value is None:
        return None
    if not isinstance(value, str) or not value.strip():
        raise TaskFileError(f"{path}: permission-mode must be a non-empty string")
    provider = data.get("provider", DEFAULT_PROVIDER)
    if provider not in {"claude", "agy"}:
        raise TaskFileError(f"{path}: permission-mode is only supported by providers 'claude' and 'agy'")
    return value.strip()


def _opt_auto(path: Path, data: dict, provider: str) -> bool:
    value = data.get("auto", False)
    if not isinstance(value, bool):
        raise TaskFileError(f"{path}: auto must be a boolean, got {value!r}")
    if value and provider not in {"opencode", "agy"}:
        raise TaskFileError(f"{path}: auto is only supported by providers 'opencode' and 'agy'")
    return value


def _opt_budget(path: Path, data: dict, provider: str) -> float | None:
    value = data.get("max-budget-usd")
    if value is None:
        return None
    # bool is a subclass of int; reject it explicitly.
    if isinstance(value, bool) or not isinstance(value, (int, float)) or value <= 0:
        raise TaskFileError(f"{path}: max-budget-usd must be a positive number, got {value!r}")
    if provider != "claude":
        # A cap nothing enforces is worse than no cap: refuse it instead.
        raise TaskFileError(
            f"{path}: max-budget-usd is only enforced by provider 'claude', got {provider!r}"
        )
    return float(value)


def _as_positive_int(path: Path, value: object, key: str) -> int:
    # bool is a subclass of int; reject it explicitly.
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise TaskFileError(f"{path}: {key} must be a positive integer, got {value!r}")
    return value
