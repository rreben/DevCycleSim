"""
What does it cost that a waterfall process delivers later?

Produces the numbers in section 2 of analysis_agile_vs_waterfall.md:

    python examples/cost_of_delay/cost_of_delay.py results.csv
    python examples/cost_of_delay/plot_cost_of_delay.py results.csv chart.png

Uses the same stories, defects and batches as examples/rework_costs. They
belong to three features of 20 stories, which are worked off one after the
other. Two kinds of projects are evaluated, because a delay hurts them in
different ways:

- Return project: every finished feature earns money from then on.
- Regulatory project: only the day on which everything is finished counts.
"""
import argparse
import csv
import os
import sys
from collections import defaultdict
from multiprocessing import Pool

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "rework_costs"))

import rework_costs as base  # noqa: E402

FEATURE_SIZE = 20
# The benefit is measured against the planned effort. Rework is left out,
# otherwise a process would seem more valuable the more effort it wastes.
PLANNED_EFFORT = base.STORIES * sum(base.PROFILE.values())
WORKING_DAYS = 250  # per year
# Years until the benefit has paid back the planned effort. 3 years is a
# plausible assumption and not a measured value, hence the other values.
PAYBACK_YEARS = 3
PAYBACK_RANGE = (2, 3, 5, 10)
CONFIDENCE = 0.95


def simulate(seed, team, batch, factor):
    """Runs one variant and returns effort and days of delivery"""
    process = base.run_process(seed, team, 1, batch, factor, "all")
    # The feature_id of the stories stands for the batch here, so that batch
    # and feature can have different sizes. The feature follows from the
    # position of the story: STORY-01 to STORY-20 are feature 1 and so on.
    finished = {
        story.story_id: story.tasks[-1].completed_on_day
        for story in process.finished_work
    }
    days = [finished[story_id] for story_id in sorted(finished)]
    features = [
        max(days[i:i + FEATURE_SIZE])
        for i in range(0, base.STORIES, FEATURE_SIZE)
    ]
    row = {
        "seed": seed, "team": team, "batch": batch, "factor": factor,
        "effort": process.get_summary().total_effort,
        "duration": max(days), "mean_story_delivery": sum(days) / len(days),
    }
    row.update({f"feature_{i + 1}": d for i, d in enumerate(features)})
    return row


def run_seed(seed):
    """Runs all variants for one set of defects"""
    return [
        simulate(seed, team, batch, factor)
        for team in ("fixed", "flexible") for factor in base.FACTORS
        for batch in base.BATCHES
    ]


def lost_benefit(delay, payback_years):
    """Benefit in person days that is lost by delivering `delay` days later"""
    return PLANNED_EFFORT / payback_years * delay / WORKING_DAYS


def safe_day(durations):
    """
    First day by which at least 95 % of the runs are finished.

    This is a count of simulated runs and no formula. Only the defects differ
    between the runs. Real projects have more sources of uncertainty, so they
    need a larger reserve.
    """
    return int(np.quantile(durations, CONFIDENCE, method="inverted_cdf"))


def print_results(rows, payback_years, deadline):
    """Prints both kinds of projects for all variants"""
    groups = defaultdict(list)
    for row in rows:
        groups[row["team"], row["factor"], row["batch"]].append(row)

    def column(key, *names):
        return np.array([[row[n] for n in names] for row in groups[key]])

    features = [n for n in rows[0] if n.startswith("feature_")]
    paybacks = sorted({*PAYBACK_RANGE, payback_years})
    print("Return project: delay in days and losses in person days compared "
          "to flow.\nLost benefit by payback time in years, * = selected.\n")
    print("team     factor batch | delivery  delay | extra effort |"
          + "".join(f"{y:g}y{'*' if y == payback_years else ''}".rjust(7)
                    for y in paybacks)
          + " | delay if each story has a benefit")
    for team, factor, batch in sorted(groups):
        key, flow = (team, factor, batch), (team, factor, 1)
        delivery = column(key, *features).mean()
        delay = delivery - column(flow, *features).mean()
        effort = column(key, "effort").mean() - column(flow, "effort").mean()
        story = (column(key, "mean_story_delivery").mean()
                 - column(flow, "mean_story_delivery").mean())
        print(f"{team:8} {factor:6} {batch:5} | {delivery:8.1f} {delay:+6.1f}"
              f" | {effort:+12.1f} |"
              + "".join(f"{lost_benefit(delay, y):7.1f}" for y in paybacks)
              + f" | {story:+.1f}")

    print("\nRegulatory project: day on which everything is finished\n")
    print("team     factor batch | median  95% safe | "
          f"in time for day {deadline}")
    for team, factor, batch in sorted(groups):
        days = column((team, factor, batch), "duration")
        print(f"{team:8} {factor:6} {batch:5} | {np.median(days):6.0f} "
              f"{safe_day(days):9} | {(days <= deadline).mean():.0%}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("output", help="CSV file for the single runs")
    parser.add_argument(
        "--runs", type=int, default=200,
        help="runs per variant, each with other defects (default: "
             "%(default)s)")
    parser.add_argument(
        "--payback-years", type=float, default=PAYBACK_YEARS,
        help="return project: years until the benefit has paid back the "
             "planned effort (default: %(default)s)")
    parser.add_argument(
        "--deadline", type=int, default=90,
        help="regulatory project: due day (default: %(default)s)")
    args = parser.parse_args()
    if args.payback_years <= 0:
        parser.error("--payback-years must be positive")

    with Pool() as pool:
        rows = [row for result in pool.imap(run_seed, range(args.runs))
                for row in result]
    with open(args.output, "w", newline="") as f:
        writer = csv.DictWriter(f, rows[0])
        writer.writeheader()
        writer.writerows(rows)
    print_results(rows, args.payback_years, args.deadline)


if __name__ == "__main__":
    main()
