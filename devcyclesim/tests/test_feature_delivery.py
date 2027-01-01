"""Tests for the mean delivery day per feature in the simulation summary"""
from devcyclesim.src.process import Process, ResourcePlan
from devcyclesim.src.user_story import Phase, UserStory


def run_process(days, features):
    """One story per entry, each with one day per phase, one person per step"""
    process = Process(simulation_days=days)
    process.add_resource_plan(ResourcePlan(1, 100, 1, 1, 1, 1))
    for i, feature in enumerate(features):
        process.add(UserStory.from_phase_durations(
            f"S{i}", {phase: 1 for phase in Phase}, feature_id=feature))
    process.start()
    return process.get_summary()


def test_last_story_delivers_the_feature():
    # The stories are finished on days 4, 5, 6 and 7
    summary = run_process(20, ["A", "A", "B", "B"])
    assert summary.mean_feature_delivery == (5 + 7) / 2


def test_mixed_features_are_delivered_later():
    # Same work and same duration, but A has to wait for the third story
    summary = run_process(20, ["A", "B", "A", "B"])
    assert summary.duration == 7
    assert summary.mean_feature_delivery == (6 + 7) / 2


def test_features_count_the_same_whatever_their_size():
    summary = run_process(20, ["A", "B", "B", "B"])
    assert summary.mean_feature_delivery == (4 + 7) / 2


def test_incomplete_features_are_left_out():
    # On day 6 the last story of B is still missing
    summary = run_process(6, ["A", "A", "B", "B"])
    assert summary.mean_feature_delivery == 5
    assert not summary.is_finished
