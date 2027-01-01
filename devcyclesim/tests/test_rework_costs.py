"""Tests for rework factor default, rework aging and simulation summary"""
import json

import numpy as np
import pytest
from click.testing import CliRunner

from devcyclesim.src.cli import run
from devcyclesim.src.process import Process
from devcyclesim.src.user_story import (
    DEFAULT_REWORK_FACTOR, Phase, ReworkAging, Task, UserStory
)


def correction_days(factor, aging):
    """DEV defect found in TEST 40 days later -> days per phase"""
    origin = Task(phase=Phase.DEV, defect_discovery_phase=Phase.TEST)
    origin.complete(1)
    story = UserStory(
        "S", np.array([origin, Task(phase=Phase.TEST)], dtype=object),
        rework_factor=factor, rework_aging=aging, current_task_index=1
    )
    story.start_user_story()
    story.process_day(41)
    assert story.defect_ages == [40]
    phases = [task.phase for task in story.tasks if task.is_correction]
    return phases.count(Phase.DEV), phases.count(Phase.TEST)


@pytest.mark.parametrize("factor, aging, expected", [
    (0, ReworkAging.ALL, (1, 1)),
    (0, ReworkAging.ORIGIN, (1, 1)),
    (0.05, ReworkAging.ALL, (3, 3)),
    (0.05, ReworkAging.ORIGIN, (3, 1)),
    (0.1, ReworkAging.ALL, (5, 5)),
    (0.1, ReworkAging.ORIGIN, (5, 1)),
])
def test_rework_aging(factor, aging, expected):
    assert correction_days(factor, aging) == expected


def test_defaults():
    story = UserStory("S", np.array([Task(phase=Phase.DEV)], dtype=object))
    assert DEFAULT_REWORK_FACTOR == 0.05
    assert story.rework_factor == 0.05
    assert story.rework_aging == ReworkAging.ALL


@pytest.fixture
def stories_file(tmp_path):
    """
    Two stories. S1 has a DEV defect that is found in TEST. A long test phase
    of S0 blocks the only tester, so the defect gets old.
    """
    path = tmp_path / "stories.json"
    path.write_text(json.dumps([
        {"id": "S0", "tasks": [
            {"phase": "spec"}, {"phase": "dev"},
            {"phase": "test", "count": 41}, {"phase": "rollout"}]},
        {"id": "S1", "tasks": [
            {"phase": "spec"},
            {"phase": "dev", "defect_discovery_phase": "test"},
            {"phase": "test"}, {"phase": "rollout"}]},
    ]))
    return str(path)


def run_cli(stories_file, *args):
    result = CliRunner().invoke(run, [
        "--no-plot", "-s", stories_file,
        "--resource-plan", "1-200:2,2,1,1", *args
    ])
    assert result.exit_code == 0, result.output
    return result.output


def json_summary(stories_file, *args):
    output = run_cli(stories_file, "-t", "json", *args)
    return json.loads(output)["summary"]


def test_json_summary(stories_file):
    # S0 tests on days 3-43, S1 on day 44. Its defect was made on day 2, so
    # it is 42 days old: 1 + 42 * 0.05 = 3.1, i.e. 3 days in DEV and in TEST.
    # DEV 45-47, TEST 48-50, ROLLOUT 51.
    summary = json_summary(stories_file, "-d", "200")
    assert summary == {
        "total_effort": 48 + 6,
        "rework_effort": 6,
        "rework_share": 6 / 54,
        "mean_defect_age": 42,
        "duration": 51,
        # Both stories belong to the default feature, S1 is the last one
        "mean_feature_delivery": 51,
        "finished_stories": 2,
        "total_stories": 2,
    }


def test_cli_passes_factor_and_aging(stories_file):
    args = ("-d", "200", "--rework-factor", "0.1")
    # 1 + 42 * 0.1 = 5.2
    assert json_summary(stories_file, *args)["rework_effort"] == 10
    summary = json_summary(stories_file, *args, "--rework-aging", "origin")
    assert summary["rework_effort"] == 6


def test_text_summary_is_at_the_end(stories_file):
    output = run_cli(stories_file, "-d", "200")
    assert output.endswith(
        "Summary:\n"
        "  Total effort: 54 person days\n"
        "  Rework: 6 person days (11%)\n"
        "  Mean defect age: 42.0 days\n"
        "  Duration: 51 days\n"
        "  Mean feature delivery: day 51.0\n\n"
    )


def test_unfinished_run_is_reported(stories_file):
    output = run_cli(stories_file, "-d", "10")
    assert "no defects found" in output
    assert "Mean feature delivery: no feature finished" in output
    assert "Not finished: only 0 of 2 stories are done" in output


def test_csv_has_no_summary(stories_file):
    assert "Summary:" not in run_cli(stories_file, "-t", "csv")


def test_summary_without_stories():
    summary = Process().get_summary()
    assert summary.total_effort == 0
    assert summary.rework_share == 0
    assert summary.duration == 0
    assert summary.mean_feature_delivery is None
