from __future__ import annotations

import pytest

from sf_scheduler.taskfile import TaskFileError, parse_task_file

VALID = """\
title: Test task
path: ~/code
"""


def test_parse_valid_full(make_task):
    path = make_task(
        "t",
        """\
title: Full task
path: ~/code/app
active: false
worktree: true
hours: "22:00-06:00"
max-runs: 3
provider: opencode
""",
        body="Implement the feature.",
    )
    spec = parse_task_file(path)
    assert spec.title == "Full task"
    assert spec.path == "~/code/app"
    assert spec.active is False
    assert spec.worktree is True
    assert spec.hours == "22:00-06:00"
    assert spec.max_runs == 3
    assert spec.provider == "opencode"
    assert spec.instructions == "Implement the feature."


def test_defaults_applied(make_task):
    spec = parse_task_file(make_task("t", VALID))
    assert spec.active is True
    assert spec.worktree is False
    assert spec.hours is None
    assert spec.max_runs == 1
    assert spec.provider == "claude"
    assert spec.max_budget_usd is None


def test_budget_parsed(make_task):
    spec = parse_task_file(make_task("t", VALID + "max-budget-usd: 1.5\n"))
    assert spec.max_budget_usd == 1.5


def test_no_frontmatter(tmp_path):
    path = tmp_path / "t.md"
    path.write_text("just a body, no frontmatter\n", encoding="utf-8")
    with pytest.raises(TaskFileError, match="no YAML frontmatter"):
        parse_task_file(path)


@pytest.mark.parametrize(
    "frontmatter, match",
    [
        ("path: ~/c", "title"),
        ("title: x", "path"),
        ("title: x\npath: ~/c\nactive: maybe", "active must be a boolean"),
        ("title: x\npath: ~/c\nworktree: maybe", "worktree must be a boolean"),
        ("title: x\npath: ~/c\nmax-runs: 0", "positive integer"),
        ('title: x\npath: ~/c\nhours: "9-5"', "hours must be"),
        ("title: x\npath: ~/c\nprovider: gpt", "provider must be one of"),
        ("title: x\npath: ~/c\nmax-budget-usd: 0", "positive number"),
        ("title: x\npath: ~/c\nmax-budget-usd: true", "positive number"),
        (
            "title: x\npath: ~/c\nprovider: opencode\nmax-budget-usd: 2",
            "only enforced by provider 'claude'",
        ),
        (
            "title: x\npath: ~/c\nprovider: agy\nmax-budget-usd: 2",
            "only enforced by provider 'claude'",
        ),
    ],
)
def test_invalid_rejected(tmp_path, frontmatter, match):
    path = tmp_path / "t.md"
    path.write_text(f"---\n{frontmatter}\n---\n\nbody\n", encoding="utf-8")
    with pytest.raises(TaskFileError, match=match):
        parse_task_file(path)


def test_empty_body_rejected(tmp_path):
    path = tmp_path / "t.md"
    path.write_text(f"---\n{VALID}---\n\n", encoding="utf-8")
    with pytest.raises(TaskFileError, match="instructions body is empty"):
        parse_task_file(path)
