
import json
import os
import random
import argparse
from typing import List, Dict, Optional

# Defect rates per TASK (= one day of work), not per story. Otherwise a feature
# cut into many small stories would get more defects than the same feature cut
# into few large ones.
# Calibrated on the small story of example 10 (1 spec, 2 dev, 2 test tasks),
# which gets 0.15 spec, 0.25 dev and 0.05 test defects on average.
DEFECT_RATES = {
    "spec": 0.15,
    "dev": 0.125,
    "test": 0.025,
}

# Discovery Latency Distributions
# Defect made in phase X is found in:
DEFECT_DISCOVERY = {
    "spec": {"dev": 0.40, "test": 0.40, "rollout": 0.20},
    "dev": {"test": 0.80, "rollout": 0.20},
    "test": {"rollout": 1.00},
}

def get_weighted_choice(distribution: Dict[str, float]) -> str:
    phases = list(distribution.keys())
    weights = list(distribution.values())
    return random.choices(phases, weights=weights, k=1)[0]

def draw_defects(phase: str, num_tasks: int) -> List[Optional[str]]:
    """
    Draws for each task of a phase whether it carries a latent defect.

    Returns the phase in which the defect is discovered, or None, per task.
    """
    return [
        get_weighted_choice(DEFECT_DISCOVERY[phase])
        if random.random() < DEFECT_RATES[phase] else None
        for _ in range(num_tasks)
    ]

def generate_feature(
    feature_id: str,
    num_stories: int,
    size_profile: Dict[str, int]
) -> List[Dict]:
    """
    Generates the stories of a feature.

    The defects are drawn for the work of the whole feature, before it is cut
    into stories. With the same random state, the same amount of work gets
    identical defects, no matter how large the stories are.
    """
    defects = {
        phase: draw_defects(phase, num_stories * size_profile[phase])
        for phase in DEFECT_RATES
    }

    stories = []
    for s in range(num_stories):
        tasks = []
        for phase, count in size_profile.items():
            for i in range(s * count, (s + 1) * count):
                task = {"phase": phase, "count": 1}
                if phase in defects and defects[phase][i]:
                    task["defect_discovery_phase"] = defects[phase][i]
                tasks.append(task)

        stories.append({
            "id": f"{feature_id}-STORY-{s + 1:02d}",
            "feature_id": feature_id,
            "arrival_day": 1,
            "priority": 1,
            "tasks": tasks
        })
    return stories

def generate_scenario(
    output_dir: str, 
    filename: str, 
    num_features: int, 
    stories_per_feature: int, 
    size_profile: Dict[str, int],
    seed: int
):
    # Every scenario starts from the same seed, so that scenarios with the same
    # total work get the same defects and differ only in story size.
    random.seed(seed)

    all_stories = []
    for f in range(1, num_features + 1):
        all_stories.extend(
            generate_feature(f"FEATURE-{f}", stories_per_feature, size_profile)
        )

    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    filepath = os.path.join(output_dir, filename)
    with open(filepath, 'w') as f:
        json.dump(all_stories, f, indent=2)
    
    print(f"Generated {len(all_stories)} stories in {filepath}")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    
    # 1. Example 10: Small Stories (agile micro-tasks)
    # Profile: Spec 1, Dev 2, Test 2, Rollout 1 (Total 6)
    # 60 Stories (3 Features x 20 Stories)
    generate_scenario(
        "examples/example_10_small",
        "small_stories.json",
        num_features=3,
        stories_per_feature=20,
        size_profile={"spec": 1, "dev": 2, "test": 2, "rollout": 1},
        seed=args.seed
    )
    
    # 2. Example 11: Large Stories (controlled comparison)
    # Profile: Exactly double of Small (Spec 2, Dev 4, Test 4, Rollout 2 = 12 tasks)
    # Total Tasks should be equal to Example 10 (360 tasks)
    # 360 / 12 = 30 Stories. (3 Features x 10 Stories)
    generate_scenario(
        "examples/example_11_large",
        "large_stories.json",
        num_features=3,
        stories_per_feature=10,
        size_profile={"spec": 2, "dev": 4, "test": 4, "rollout": 2},
        seed=args.seed
    )

if __name__ == "__main__":
    main()
