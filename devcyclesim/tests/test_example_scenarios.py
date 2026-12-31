import importlib.util
import json
from pathlib import Path

import pytest

EXAMPLES = Path(__file__).parents[2] / "examples"


@pytest.fixture
def generator():
    spec = importlib.util.spec_from_file_location(
        "generate_realistic_scenarios",
        EXAMPLES / "generate_realistic_scenarios.py"
    )
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def defects_by_task(stories):
    """Defect of each task, in order, per feature and phase"""
    result = {}
    for story in stories:
        for task in story["tasks"]:
            key = (story["feature_id"], task["phase"])
            result.setdefault(key, []).append(
                task.get("defect_discovery_phase")
            )
    return result


def test_story_size_does_not_change_defects(generator, tmp_path):
    """The same work gets the same defects, however it is cut into stories."""
    small = {"spec": 1, "dev": 2, "test": 2, "rollout": 1}
    large = {phase: 2 * count for phase, count in small.items()}
    generator.generate_scenario(str(tmp_path), "small.json", 3, 20, small, 7)
    generator.generate_scenario(str(tmp_path), "large.json", 3, 10, large, 7)

    small_defects, large_defects = (
        defects_by_task(json.loads((tmp_path / name).read_text()))
        for name in ("small.json", "large.json")
    )
    assert small_defects == large_defects
    assert any(any(defects) for defects in small_defects.values())


def test_checked_in_examples_are_comparable():
    small = json.loads(
        (EXAMPLES / "example_10_small/small_stories.json").read_text())
    large = json.loads(
        (EXAMPLES / "example_11_large/large_stories.json").read_text())
    assert defects_by_task(small) == defects_by_task(large)
