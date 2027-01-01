"""
What does rework cost in a waterfall process compared to continuous flow?

Produces the numbers in section 1 of analysis_agile_vs_waterfall.md:

    python examples/rework_costs/rework_costs.py results.csv
    python examples/rework_costs/plot_rework_costs.py results.csv chart.png

All variants of a run (= one random seed) deliver the same 60 stories (360
person days) with the same defects. Only the number of stories that pass the
gates together differs. So every difference in effort is caused by the age the
defects reach before they are found.
"""
import argparse
import csv
import os
import random
import statistics
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [os.path.dirname(HERE), os.path.dirname(os.path.dirname(HERE))]

import generate_realistic_scenarios as scenarios  # noqa: E402
from devcyclesim.src.process import Process, ResourcePlan  # noqa: E402
from devcyclesim.src.process_step import ReleasePolicy  # noqa: E402
from devcyclesim.src.user_story import (  # noqa: E402
    PHASE_ORDER, Phase, ReworkAging, Task, UserStory
)

STORIES = 60
PROFILE = {"spec": 1, "dev": 2, "test": 2, "rollout": 1}
CAPACITY = (2, 4, 4, 2)
MAX_DAYS = 20000

# 1 = continuous flow, 10 = sprint, 20 = release, 60 = whole project
BATCHES = (1, 10, 20, 60)
# The defect rate and the rework factor are estimates, hence the ranges.
# Factor 0 is the control: without aging, batches must not change the effort.
RATE_SCALES = (0.5, 1, 2)
FACTORS = (0, 0.05, 0.1)
BASE_RATES = dict(scenarios.DEFECT_RATES)


class FastProcess(Process):
    """Skips the daily statistics, which take most of the time"""

    def end_of_day_processing(self, day):
        pass


class FlexibleProcess(FastProcess):
    """
    A team in which everybody can do every job, work close to rollout first.

    Why: with a fixed team, people idle while a batch waits at a gate. That
    makes the project longer and the defects older. This variant is the best
    case for waterfall and shows what remains without that handicap.
    """

    def start_of_day_processing(self, day):
        self._process_completed_stories()
        free = sum(CAPACITY)
        for step in (self.rollout_step, self.test_step, self.dev_step,
                     self.spec_step):
            demand = step.count_input_queue() + step.count_work_in_progress()
            if step is self.spec_step:
                demand += len(self.backlog)
            step.capacity = min(free, demand)
            free -= step.capacity
        self._move_from_backlog_to_spec()


def run_process(seed, team, rate_scale, batch, factor, aging):
    """Runs one variant until all stories are finished, returns the process"""
    for phase, rate in BASE_RATES.items():
        scenarios.DEFECT_RATES[phase] = rate * rate_scale
    # The defects are drawn for all stories before they are put into batches,
    # so they are identical for every batch size.
    random.seed(seed)
    stories = scenarios.generate_feature("ALL", STORIES, PROFILE)

    if team == "flexible":
        process = FlexibleProcess(simulation_days=0)
    else:
        process = FastProcess(simulation_days=0)
        process.add_resource_plan(ResourcePlan(1, MAX_DAYS, *CAPACITY))
    for phase in PHASE_ORDER[:3]:
        process.set_step_release_policy(phase, ReleasePolicy.BATCH_FEATURE)

    for i, story in enumerate(stories):
        tasks = []
        for entry in story["tasks"]:
            found_in = entry.get("defect_discovery_phase")
            tasks.append(Task(
                phase=Phase(entry["phase"]),
                defect_discovery_phase=Phase(found_in) if found_in else None
            ))
        process.add(UserStory(
            story["id"], np.array(tasks, dtype=object),
            feature_id=f"BATCH-{i // batch}",
            rework_factor=factor, rework_aging=ReworkAging(aging)
        ))

    process.start()  # 0 days, only prepares the gates
    day = 0
    while len(process.finished_work) < STORIES:
        day += 1
        if day > MAX_DAYS:
            raise RuntimeError("Simulation does not finish")
        process.process_day(day)
    return process


def simulate(seed, team, rate_scale, batch, factor, aging):
    """Returns the key figures of one variant"""
    summary = run_process(
        seed, team, rate_scale, batch, factor, aging
    ).get_summary()
    return {
        "seed": seed, "team": team, "rate_scale": rate_scale, "batch": batch,
        "factor": factor, "aging": aging,
        "effort": summary.total_effort, "rework": summary.rework_effort,
        "defect_age": summary.mean_defect_age or 0,
        "duration": summary.duration,
    }


def run_seed(seed):
    """Runs all variants for one set of defects"""
    variants = [
        (team, scale, batch, factor, "all")
        for team in ("fixed", "flexible") for scale in RATE_SCALES
        for batch in BATCHES for factor in FACTORS
    ] + [
        (team, 1, batch, factor, "origin")
        for team in ("fixed", "flexible")
        for batch in BATCHES for factor in FACTORS[1:]
    ]
    return [simulate(seed, *variant) for variant in variants]


def print_results(rows):
    """Prints the means of all variants and their extra effort over flow"""
    groups = defaultdict(list)
    for row in rows:
        key = tuple(row[k] for k in (
            "team", "aging", "rate_scale", "factor", "batch"))
        groups[key].append(row)

    print("team      aging   rates factor batch | effort  extra  rework  "
          "age  duration")
    for key in sorted(groups):
        def mean(name, group=key):
            return statistics.mean(row[name] for row in groups[group])

        team, aging, scale, factor, batch = key
        effort = mean("effort")
        extra = effort / mean("effort", key[:-1] + (1,)) - 1
        print(f"{team:9} {aging:7} {scale:5} {factor:6} {batch:5} | "
              f"{effort:6.0f} {extra:+6.1%} {mean('rework') / effort:7.1%} "
              f"{mean('defect_age'):4.0f} {mean('duration'):9.0f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", help="CSV file for the single runs")
    parser.add_argument(
        "--runs", type=int, default=200,
        help="runs per variant, each with other defects (default: "
             "%(default)s)")
    args = parser.parse_args()

    with Pool() as pool:
        rows = [row for result in pool.imap(run_seed, range(args.runs))
                for row in result]
    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print_results(rows)


if __name__ == "__main__":
    main()
