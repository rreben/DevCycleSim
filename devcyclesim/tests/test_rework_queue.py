"""Tests for the place of stories in rework in the input queues"""
import numpy as np

from devcyclesim.src.process import Process, ResourcePlan
from devcyclesim.src.user_story import Phase, Task, UserStory


def make_story(story_id, *tasks):
    """
    Tasks are written as "phase" or "phase>phase in which its defect is found".
    Factor 0, so that each correction phase takes exactly one day.
    """
    result = []
    for entry in tasks:
        phase, _, found_in = entry.partition(">")
        result.append(Task(
            phase=Phase(phase),
            defect_discovery_phase=Phase(found_in) if found_in else None
        ))
    return UserStory(
        story_id, np.array(result, dtype=object), rework_factor=0
    )


def finish_days(stories, *plans):
    """Runs the stories and returns the day on which each one is finished"""
    process = Process(simulation_days=40)
    for plan in plans:
        process.add_resource_plan(ResourcePlan(*plan))
    for story in stories:
        process.add(story)
    process.start()
    assert len(process.finished_work) == len(stories)
    return {
        story.story_id: story.tasks[-1].completed_on_day
        for story in process.finished_work
    }


def long_test(story_id):
    return make_story(
        story_id, "spec", "dev", "test", "test", "test", "rollout")


def test_retest_comes_before_waiting_stories():
    # A is tested on day 3, its defect is fixed on day 4. Meanwhile, the only
    # tester works on B (days 4-6). The retest of A must not wait for C.
    stories = [
        make_story("A", "spec", "dev>test", "test", "rollout"),
        long_test("B"), long_test("C")
    ]
    days = finish_days(stories, (1, 40, 3, 3, 1, 3))
    assert days == {"A": 8, "B": 7, "C": 11}


def test_priority_holds_in_every_phase_of_the_correction():
    # The spec defect of A is found on day 3 and fixed on day 4. A then needs
    # the only developer, who works on B (days 3-5), before C does.
    stories = [
        make_story("A", "spec>test", "dev", "test", "rollout"),
        make_story("B", "spec", "dev", "dev", "dev", "test", "rollout"),
        make_story("C", "spec", "dev", "dev", "dev", "test", "rollout"),
    ]
    days = finish_days(stories, (1, 40, 3, 1, 1, 1))
    assert days == {"A": 8, "B": 7, "C": 11}


def test_no_priority_after_the_correction():
    # Nobody does rollouts before day 10. B is waiting there since day 4, the
    # corrected story A since day 6, so B goes first.
    stories = [
        make_story("A", "spec", "dev>test", "test", "rollout"),
        make_story("B", "spec", "dev", "test", "rollout"),
    ]
    days = finish_days(stories, (1, 9, 2, 2, 2, 0), (10, 40, 2, 2, 2, 1))
    assert days == {"B": 10, "A": 11}


def test_rework_written_as_ordinary_tasks_queues_up_for_the_retest():
    # Same work as in the first test, but the simulation cannot know that the
    # second test is a retest. So A waits for C.
    stories = [
        make_story("A", "spec", "dev", "test", "dev", "test", "rollout"),
        long_test("B"), long_test("C")
    ]
    days = finish_days(stories, (1, 40, 3, 3, 1, 3))
    assert days == {"A": 11, "B": 7, "C": 10}
