# DevCycleSim

DevCycleSim is a Python-based simulation framework for modeling agile development processes. It simulates the flow of work items (user stories) through the phases of Specification, Development, Testing, and Rollout - with built-in error handling and rework dynamics.

## Summary

The program in this repository is DevCycleSim, a Python-based simulation framework designed to model and analyze agile software development processes.

### Goal of the Program
The primary goal of DevCycleSim is to simulate the flow of work items (user stories) through the software development lifecycle (SDLC). It treats the development process like a factory production line, allowing you to investigate how different factors—such as team size, resource allocation, and rework rates—affect the overall efficiency and lead time of software delivery.

### Key Concepts & Features

**Phased Workflow:** It models the SDLC in four distinct phases:

* Specification
* Development
* Testing
* Rollout

**Resource Constraints:** Each phase has a limited capacity (number of people/resources). A user story can only be worked on if there is available capacity in that phase.

**Sequential Tasks:** User stories are modeled as a sequence of tasks. A story must complete all tasks in its current phase before moving to the next.

**Rework Dynamics:** Instead of just "errors," the simulation models rework. If a story fails a phase (e.g., testing), it can be sent back to a previous phase (e.g., development), simulating real-world bug fixing cycles.

**Resource Planning:** You can define "Resource Plans" to change team capacity over time (e.g., "Days 1-20: 2 Developers, Days 21-40: 4 Developers").
Detailed Statistics: The simulation tracks metrics like Lead Time, Work in Progress (WIP), and Efficiency, allowing you to identify bottlenecks in your process.
How it Works
You run the simulation via a CLI tool (devcyclesim), providing it with:

**User Stories:** A JSON file defining the work items and their size (effort required in each phase).
Resource Plan: A configuration of how many people are working in each phase.

**Waterfall vs. Flow:** Ready-made analyses show what large batches cost compared to continuous flow:

* [The Cost of Rework](#the-cost-of-rework): extra effort, because defects are found later
* [The Cost of Delay](#the-cost-of-delay): lost benefit and missed deadlines, because features are delivered later

The results and their limits are discussed in [analysis_agile_vs_waterfall.md](analysis_agile_vs_waterfall.md) (German).

**Duration:** How many "simulation days" to run.
The output (CSV, JSON, or Text) shows you exactly where stories are stuck, how long they take to complete, and how utilized your team is throughout the project.

## Idea

The simulation represents the software development process as a factory where user stories (features/modules) pass through different production stations. Each user story has specific time requirements (in days) for the Specification, Development, Testing, and Rollout phases. For example, a story might require 1 day for Specification, 2 days for Development, 1 day for Testing, and 1 day for Rollout.

A key aspect is that a user story can only move to the next phase once its current phase is fully completed. In each phase, one person can only work on one user story at a time. So if a story requires 3 days of specification work, it occupies one full capacity unit for those 3 days. With a capacity of 2 units in the "Specification phase", a maximum of 2 stories can be processed in parallel.

Special features of the simulation:

- Flexible resource planning through ResourcePlans that define different capacities for various time periods
- Detailed statistics for each simulation day
- Support for rework by returning stories to earlier phases
- Prioritization of rework through automatic placement at the front of the queue, until the correction is complete (see [Priority of corrections](#priority-of-corrections))
- Configurable story generation with random or predefined properties

This detailed modeling enables the investigation of resource constraints and process dynamics, providing valuable insights into the practical application of agile practices.

## How the simulation is working

### Modelling tasks and user stories

The most basic element in the simulation is a task. To keep things simple a task always takes one day and only one person can work on a task for that day.

![The most basic element in the simulation is the task](images/This_is_a_task.png)

There are various types of tasks. These tasks belong to phases and can only be worked on the given phase.

![There are various types of tasks. These tasks belong to phases and can only be worked on the given phase](images/Types_of_tasks.png)

In the simulation we will focus on user stories and there progress through the Software-Development Live Cycle. User stories are modeled as a sequence of tasks.

![User stories are a sequence of tasks](images/User_story.png)

User stories can be of various sizes. The relation of effort between the different phase can vary between different user stories.

![User stories can be of various sizes and relation between phases](images/Big_user_story.png)

User stories can be completed by completing each task in the given sequence specified for the given use story.

![A user story has to be worked on according to the sequence of tasks. A given task has to be worked on in the proper process step or process hase.](images/Task_by_task.png)

### Modelling errors and rework

We do not simulate errors, instead we model the rework necessary to fix the errors.

![We do not simulate errors, instead we model the rework necessary to fix the errors](images/Rework.png)

### Modelling the software development process

We simulate the software development life cycle (SDLC for short) as a sequence of process step. Each process step represents a phase in the SDLC and  can on the specific tasks in each user story. We can think of the process steps like machines in a factory. The parts in a factory are like the user stories in the SDLC. Like parts in a factory the user stories flow through the different process steps.

![Work from backlog to finished features in production](images/The_software_development_process.png)

The number of ressources for each step are limited and specified for the szenario in the simulation. The number of ressources caps the number of user stories that can be worked on at the given simulation day.

![The actual work is done in each process step / phase](images/Process_step.png)

### Modelling Ressource Allocation

The persons / ressources for each process-step / phase can be allocated and reallocated on a daily basis. We can specify "1-20:2,3,3,1" and "21-30:2,2,2,4" meaning that in the simulation days 1 till 20 we have 2 ressources for specification, 3 for development, three for test and 1 for rollout. From day 21 till day 30 we have 2,2,2,4 respectively. We call this a
resourceplan. We can set many ressourceplans following each other through teh simulation. We can set process steps to zero ressources. So everything has to wait in the input-queue of that step. By this we can simulate a situation where for example tests and rollouts are only performed in given time intervals.

![Ressource Plan](images/Ressource_plan.png)

### Modelling time

We move user stories, complete tasks in time increments with a fixed "Takt". This is inspired from flow engineering and
lean production. I think of these time increments as "simulation days". So each day tasks get completed and user stories might move to the next phase if all tasks of the given phase are completed.

If you want to use hours or some other time increment, you can just reinterpret the "simulation day".

### How is the simulation working?

![How the simulation algorithm is working](images/Algorithm.png)

The simulation works on several levels. And there is a processing for the start of the day, the main part of the day and the end of the day in the two top-levels:

**Process level:** In the process level user stories are transported from one process-step / machine / SDLC phase to the next. If there are errors / if there is rework necessary user stories might be sent back to previous steps.

**ProcessStep level:** A process step represents a step in the process. There are the steps specification, development, test and roll-out. Each morning (in ```start_of_day_processing()```) the workload is adjusted to capacity (in ```adjust_workload_to_capacity()```). If there are free capacities for the day new user stories are moved from the input queue to the Work-in-Process queue. If a rework comes in, it goes to the front of the input queue and is the next to be worked on as soon as somebody is free. It does not interrupt work in progress. User stories are only sent back from Work-in-Process to the input queue if there is a reduction in capacity / ressources in comparison to the previous day.

**UserStory level:** The user story keeps track of the status and the tasks that have been completed so far. When a task is completed the task pointer is moved to the next task (which could be worked on the next day). If this task is another phase. Then the UserStory is set to "complete" for this phase. The ProcessStep will then move it to the "Complete" Queue. Note that we just check whether the next step is from a different phase, as there might be rework. In this sense "complete" means the ressources working in the process step are considering the work done and think it is ready for the next phase.

**Task level:** A task is either done or not done (yet). The day of completion is stored for reporting purposes.

A lot of data is gathered during the simulation. Mostly in the evening (```end_of_day_processing()```).

## Example 1 - A perfectly balanced schedule

Let us study some very simple szenarios. In this example we have the following team:

![A team of 2 Sec, 3 Dev, 3 Test and 1 Rollout](images/Team_perfectly_balanced.png)

Let's say we have a feature that needs a total of 180 person days to get finished. Then in this simple scenario let us assume, that we decompose the work in 20 user stories, each with 9 tasks. Like so:

![A small story with 2 Spec, 3 Dev, 3 Test and 1 Rollout Task](images/small_story.png)

As you can see the number of tasks perfectly matches the capacity within our team. The Team should be able to work very smoothely and efficiently on these stories. There should not be a bottleneck in our team. Every process step has the perfect capacity to do the job.

Although we have 3 Dev ressources in our team, one ressource can only work on one task at a time. This is a good assumption because in order to get coding done developers need some uninterrupted time to do their work. This assumption ensures that you can't speed up the work on user stories beyound the "ideal velocity".

So this means, that the teams needs 9 days to finish the first user story. Not more than two user stories can be specified simultaneously. For Dev and Test this number is 3. Only one user story can be released per day (as there is only one ROLLOUT ressource). So one story per day would be the ideal / fastest velocity.

So how do we run the simulation? First we prepare a json file with 20 of these user stories. You find the json file in the ```examples/example_1``` folder of this repo.

We start the simulation with the following command:

```bash
devcyclesim run --output-format csv --stories-file examples/example_1/base_small_user_stories.json --duration 50 --resource-plan "1-50:2,3,3,1"
```

So we simulate for 50 days and we set the size of the team to Spec: 2, Dev: 3, Test: 3, Rollout: 1.

In the output wie see thow the user stories are processed by the team:

![User stories are done task by task](images/Processing_of_small_stories.png)

Each row represents a simulation day, the first column is the number of the day in the simulation. So we have to read the diagram from the top to the bottom.

The other columns are each representing a user story. Whenever a task is completed by the team, then this shown in the array at the given day for the user story which contains the task.

The kind of work is indicate by a letter (S: Spec, D: Dev, T: Test, R: Rollout).

Closely inspect this graph. There are some "holes", e.g. on day 5 user story 4 has to wait for dev capacity, because user stories 1,2 and 3 already are in development. So no Dev ressource is available on day 5. The ressource shortage will be gone, when user story 1 is finished in development and is ready for testing.

We can plot the overal work like so:

![The result of the simulation](images/Sim_result_small_stories.png)

The columns in the background indicate the utilization of the team ressources. So from day 9 to day 20 the team is "fully loaded".

The first user story (user-story-1) is completed on day 9 (we have 9 tasks in each story). So then after day 9 the burn-down chart is going down. The burn down chart shows the fully completed / finished user-stories (measured in number of tasks). The Work that is done starts on day one (tasks completed cumulative). As we have 9 ressources in the team max 9 tasks can be completed per day. There are twenty user stories in the backlog, so the whole backlog is worth 180 day.

The work is finished after day 28. So 28 days is the lead time for the feature that corresponds to the 20 user-stories.

The work in process is lower then 50. So max < 50 tasks are in process for the whole team.

Efficiency is calculated like so:

```math
[number of tasks in backlog] / [leadtime] * [teamsize]
```

So the efficiency is 71%.

## Example 2 - A perfectly balanced schedule but big user stories

So we have the exact same team setup as in example 1. We also have the same feature with 180 days / tasks of work.

However instead of 20 small user stoires, we have 10 big user stories. Each is build like so:

![A small story with 4 Spec, 6 Dev, 6 Test and 2 Rollout Task](images/big_story.png)

With the same considerations we conclude that the team will need at least 18 days to finish the first story.

Again we prepare a json file with the 10 user stories, that you can find in the examples folder. When we run the simulation. We get the following pattern.

![User stories are done task by task](images/Processing_of_big_stories.png)

We can plot the overal work like so:

![The result of the simulation](images/Sim_result_big_stories.png)

The lead time is 36 days. The team is only "fully loaded" on two days. The efficiency is 56 % and there are up to >90 tasks "in the system" for the team (WIP).

The lead time is 36 days. The team is only "fully loaded" on two days. The efficiency is 56 % and there are up to >90 tasks "in the system" for the team (WIP).

## Batching vs. Continuous Flow

By default, DevCycleSim simulates a continuous flow (Agile/Lean): as soon as a user story is finished in one phase (e.g. Development), it is available for the next phase (e.g. Testing).

However, you can also simulate "Batching" or "Waterfall-like" behavior where a phase only releases work when a whole feature is completed.

### Example: Waterfall (Gatekeeping)

If you want to simulate that **Testing** only starts after **all** stories of a feature have finished **Development** (Phased approach):

```bash
devcyclesim run ... --batch-phases dev
```

If you want to simulate that **Rollout** only starts after the whole feature has been **Tested** (UAT approval gate):

```bash
devcyclesim run ... --batch-phases test
```

You can combine them. To simulate a strict Waterfall (Spec -> Dev -> Test -> Rollout, with gates between each):

```bash
devcyclesim run ... --batch-phases spec,dev,test
```

Rework is not held back by the gates: a story that is sent back to an earlier phase leaves immediately, and it passes a gate that its feature has already passed without waiting again. As long as a story is in rework, however, it is not finished, so gates its feature has not passed yet stay closed.

This will likely increase Lead Time significantly compared to continuous flow, as work piles up (Inventory/WIP) before moving to the next stage in big chunks.

## Example 3

A perfectly balanced plan, however only specification and development overlap here. The tests are started - in the sense of classical system integration tests - only when development is finished. The rollout also only occurs after the tests are completed.
The comparison with Example 1 shows the dramatic increase in lead time and work in progress due to the non-agile approach.

Even though the rollout phase would probably need to be modeled differently and is shorter compared to the other phases, the effect on lead time can already be demonstrated in this simple modeling scenario.

We adapt the resource plans so that they fit the more waterfall-like approach.

```bash
devcyclesim run --output-format csv --stories-file examples/example_1/base_small_user_stories.json --duration 80 --plot --resource-plan "1-24:2,3,0,0" --resource-plan "25-45:2,3,3,0" --resource-plan "46-80:2,3,3,1"
```

The result of the simulation looks as follows:

![Small user stories with conventional integration testing approach](images/SIT_small_user_stories.png)

The lead time is 66 days. Only on day 66 is all work available in production.

## Example 4

Analoges Vorgehen für die großen User-Stories aus Example 2 führt über:

```bash
devcyclesim run --output-format csv --stories-file examples/example_2/base_big_user_stories.json --duration 80 --plot --resource-plan "1-28:2,3,0,0" --resource-plan "29-52:2,3,3,0" --resource-plan "53-80:2,3,3,1"
```

zu:

![Big user stories with conventional integration testing approach](images/SIT_big_user_stories.png)

The lead time is 73 days.

## Example 5

We can now simulate error situations and analyze the impact of errors on process throughput.

We assume an error rate of 20% in development. In this scenario, we do not assume errors in the specification phase. This means that every 5th development task is assumed to have an error. As a result, after testing, the user story will require an additional development task (for fixing) and a test task (for retesting).

We have 20 user stories with 3 dev tasks each, resulting in 60 dev tasks. With a 20% error rate, we expect 12 tasks to require rework. We model this in user stories whose task numbers are divisible by 5.

These are the user stories: 2, 4, 5, 7, 9, 10, 12, 14, 15, 17, 19, 20.

Each of these receives 2 additional tasks (one dev for fixing and one test for retesting). This increases the total workload from 180 tasks to 204 tasks (+13%).

The result is as follows:

![Delay due to errors in development](images/Sim_result_small_stories_errors.png)

Corresponding command:

```bash
devcyclesim run --output-format csv --stories-file examples/example_5/error_small_user_stories.json --duration 80 --plot --resource-plan "1-80:2,3,3,1"
```

The lead time increases due to errors (compare Example 1) from 29 to 35 days (+20%).

With a conventional integration test approach (testing starts only after development is finished), the following result is obtained:

![Delay due to errors in development with conventional integration testing](images/Sim_result_small_stories_errors_SIT.png)

The lead time increases from 66 to 69 days (+5%). So, purely by the numbers, the conventional approach is relatively resilient to errors. However, it is clear that throughout the test phase, developers are repeatedly required for 2-day intervals. In practice, it is likely difficult to use this time efficiently for the next release.

Here is the command for this simulation:

```bash
```bash
devcyclesim run --output-format csv --stories-file examples/example_5/error_small_user_stories.json --duration 80 --plot --resource-plan "1-24:2,3,0,0" --resource-plan "25-48:2,3,3,0" --resource-plan "49-80:2,3,3,1"
```

## Example 6 - Feature Flow Analysis

In this scenario, we want to visualize how a specific feature (a group of 20 user stories) flows through the development process amidst the background noise of other features. We have 3 features in total, each with 20 user stories.

We want to highlight "FEATURE-1" to see its progress specifically.

Command:

```bash
devcyclesim run --stories-file examples/example_6/three_features.json --duration 100 --resource-plan "1-50:2,4,4,2" --plot --highlight-feature "FEATURE-2"
```

Result:

![Feature Highlighting Example - FEATURE-1 is colored, others are gray](images/Feature_Flow_Highlighting.png)

This visualization technique renders the target feature in vibrant colors while fading all other work into grayscale. This allows for immediate visual identification of where the specific feature is in the pipeline and how it is being processed relative to the overall system load.

## Example 7 - Fewer but Bigger Stories

This example is analogous to Example 6, but tests the impact of batch size.
- **Same total work**: 3 features, same total number of tasks.
- **Different distribution**: Instead of 20 small stories per feature, we have **10 large stories** per feature. Each story has double the task count of Example 6.

Command:

```bash
devcyclesim run --stories-file examples/example_7/three_features.json --duration 100 --resource-plan "1-50:2,4,4,2" --plot --highlight-feature "FEATURE-1"
```

Result:

![Feature Highlighting Example 7 - Bigger Stories](images/Feature_Flow_Highlighting_Big.png)

This allows comparing the flow efficiency of smaller vs larger work items (Batch Size).

## Examples 10 and 11 - Story Size with Defects

Both examples contain the same work (3 features, 360 tasks), cut into 60 small stories (Example 10) or 30 large stories (Example 11). Defects are drawn per task, before the work is cut into stories. So both examples contain exactly the same defects and differ only in story size.

```bash
devcyclesim run --stories-file examples/example_10_small/small_stories.json --duration 150 --resource-plan "1-150:2,4,4,2"
devcyclesim run --stories-file examples/example_11_large/large_stories.json --duration 150 --resource-plan "1-150:2,4,4,2"
```

Add `--batch-phases spec,dev,test` to compare with a waterfall process. To draw other defects, run `python examples/generate_realistic_scenarios.py --seed 7` (this overwrites both files).

## The Cost of Rework

The later a defect is found, the more expensive it can be to fix, because people have to get back into old work. This section explains which parameters control this and shows their effect in an example.

### Where defects come from

Defects are part of the stories file. A task with a `defect_discovery_phase` contains a hidden defect that is found when the story is worked on in that phase:

```json
{
  "id": "STORY-01",
  "feature_id": "FEATURE-1",
  "tasks": [
    {"phase": "spec"},
    {"phase": "dev", "defect_discovery_phase": "test"},
    {"phase": "dev"},
    {"phase": "test", "count": 2},
    {"phase": "rollout"}
  ]
}
```

Here the first development day produces a defect that is found on the first test day. The story then goes back and passes all phases from the origin of the defect to its discovery again, in this case development and testing. With `"count": 3`, each of the three tasks would contain a defect of its own.

### How long the correction takes

Each phase of the correction takes this many days, rounded to whole days:

```
1 + age of the defect * rework factor
```

The age is the number of days between making and finding the defect. Waiting times count, and this is why batches matter: a story that waits at a gate gets older, and so do its defects.

| Parameter | What it controls | Effect |
|---|---|---|
| `defect_discovery_phase` (stories file) | Which tasks contain a defect and where it is found | More defects mean more rework. Defects found in a later phase are older and have to pass more phases again. |
| `--batch-phases` | Which phases release their stories only when the whole feature is ready | Stories wait for each other, so defects get older before they are found. |
| `feature_id` (stories file) | Which stories form a batch | The larger the batch, the longer the wait. Stories without a `feature_id` all belong to the same batch. |
| `--rework-factor` (default 0.05) | How much each day of age adds to a correction phase | 0: old defects cost the same as new ones. 0.05: one extra day per phase for every 20 days of age. 0.1: one for every 10 days. |
| `--rework-aging` (default `all`) | Which correction phases get more expensive | `all`: every phase, because everybody has to get back into the topic. `origin`: only the phase that made the defect; the phases after it take one day each. |

For example, a development defect is found in testing after 40 days. The correction takes:

| | `--rework-aging all` | `--rework-aging origin` |
|---|---|---|
| `--rework-factor 0` | 1 dev + 1 test = 2 days | 1 dev + 1 test = 2 days |
| `--rework-factor 0.05` | 3 dev + 3 test = 6 days | 3 dev + 1 test = 4 days |
| `--rework-factor 0.1` | 5 dev + 5 test = 10 days | 5 dev + 1 test = 6 days |

Because of the rounding, a factor of 0.05 has no effect on defects younger than 10 days.

### Priority of corrections

A story in correction is always next in line. It goes to the front of the input queue in every phase of the correction: on the way back to the origin of the defect, and on the way forward again, for example for the retest. It does not interrupt work that has already started. Once the correction is complete, the story queues up at the end like all others.

The priority has two effects:

- A corrected story does not have to wait behind the next batch for its retest. Otherwise the same defect would cost no waiting at all or many days, depending on the day it is found.
- Stories that have not been tested yet wait a little longer, so their defects get older. This matters most if the whole project is one batch, because then all stories are waiting for their test at the same time.

There is no option to change this rule. It only applies to defects given by a `defect_discovery_phase`. If you write rework into a story as ordinary tasks, as in [Example 5](#example-5), the story only has priority on the way back: the simulation cannot tell its retest from normal work.

**Older versions:** up to January 2027, corrected stories went to the end of the queue on the way forward. Results with defects from older versions are therefore not comparable. In the averages below, batches of 10 and 20 stories used to take longer and batches of 60 stories less time.

### Example simulation

We use the 60 small stories of Example 10. They belong to 3 features of 20 stories each and contain defects. First we simulate continuous flow:

```bash
devcyclesim run --no-plot --stories-file examples/example_10_small/small_stories.json --duration 150 --resource-plan "1-150:2,4,4,2"
```

The output ends with a summary:

```
Summary:
  Total effort: 435 person days
  Rework: 75 person days (17%)
  Mean defect age: 3.1 days
  Duration: 45 days
  Mean feature delivery: day 35.7
```

Now the same stories with the same defects in a waterfall process, in which each feature passes the gates as a whole:

```bash
devcyclesim run --no-plot --stories-file examples/example_10_small/small_stories.json --duration 150 --resource-plan "1-150:2,4,4,2" --batch-phases spec,dev,test
```

```
Summary:
  Total effort: 516 person days
  Rework: 156 person days (30%)
  Mean defect age: 18.7 days
  Duration: 88 days
  Mean feature delivery: day 76.3
```

The stories themselves take 360 person days in both cases. In the waterfall process, defects are about 19 instead of 3 days old when they are found. This doubles the rework, and the total effort rises by 19 %. The effort only counts days actually worked, so idle time at the gates is not the reason.

To see how much this depends on the parameters, add them to both commands:

| Parameters | Effort with flow | Effort with waterfall | Difference |
|---|---|---|---|
| `--rework-factor 0` | 431 | 431 | none |
| `--rework-factor 0.05 --rework-aging origin` | 432 | 462 | +7 % |
| `--rework-factor 0.05` (default) | 435 | 516 | +19 % |
| `--rework-factor 0.1` | 457 | 592 | +30 % |

With factor 0, the waterfall process only takes longer (73 instead of 44 days) but needs no additional effort. So the extra effort comes only from the age of the defects.

**Keep in mind:** the rework factor is an estimate, and studies disagree on whether old defects really cost more. Compare several values instead of relying on a single run. If the summary says "Not finished", increase `--duration` before you compare.

This example is a single run. [analysis_agile_vs_waterfall.md](analysis_agile_vs_waterfall.md) (German) contains averages of 200 runs with different batch sizes and defect rates. To reproduce them:

```bash
python examples/rework_costs/rework_costs.py results.csv
python examples/rework_costs/plot_rework_costs.py results.csv chart.png
```

The first command prints a table and saves the single runs in `results.csv`. With `--runs` you choose how many runs each variant gets, each with other defects (default: 200). The second command draws the chart.

## The Cost of Delay

Large batches do not only cause more rework, they also deliver later. What a delay costs depends on the project:

- **Return project:** every finished feature brings a benefit from then on. Each day of delay costs the benefit of that day.
- **Regulatory project:** everything has to be finished by a deadline. Being earlier has no value, being later is a problem.

### Delivery day in a single run

The summary of each simulation contains the line `Mean feature delivery`. This is the average day on which the features were delivered. A feature counts as delivered when its last story is finished, because a single story is rarely of use on its own. It needs no option, but the stories need a `feature_id`, otherwise they all count as one feature.

The two runs of Example 10 [above](#example-simulation) show the delay:

| Example 10 | Mean feature delivery | Duration |
|---|---|---|
| Flow | day 35.7 | 45 days |
| Waterfall | day 76.3 | 88 days |

On average, the waterfall process delivers each feature about 41 working days later.

### Comparing both kinds of projects

The script `cost_of_delay.py` compares continuous flow with batches of 10, 20 and 60 stories and turns the delay into costs. It simulates 60 stories in 3 features, 200 times with different defects:

```bash
python examples/cost_of_delay/cost_of_delay.py results.csv
python examples/cost_of_delay/plot_cost_of_delay.py results.csv chart.png
```

The first command prints the tables below and saves the single runs in `results.csv`. The second one draws the chart.

| Option | What it controls | Default |
|---|---|---|
| `output` (required) | CSV file for the single runs | |
| `--payback-years` | Return project: years until the benefit has paid back the planned effort of 360 person days. Fewer years mean a higher benefit per day, so a delay costs more. | 3 |
| `--deadline` | Regulatory project: working day by which everything has to be finished | 90 |
| `--runs` | Runs per variant. More runs give more stable numbers but take longer. | 200 |

These are options of the script, not of `devcyclesim run`. For example, for a project that pays back in 1.5 years or has to be finished by day 60:

```bash
python examples/cost_of_delay/cost_of_delay.py results.csv --payback-years 1.5 --deadline 60
```

### Reading the output

The script prints all variants: a fixed team (2,4,4,2) and a flexible team in which everybody can do every job, each with rework factors 0, 0.05 and 0.1. This is the part for the fixed team and the default factor 0.05.

**Return project** (delay in days, effort and lost benefit in person days, compared to flow):

```
team     factor batch | delivery  delay | extra effort |     2y    3y*     5y    10y | delay if each story has a benefit
fixed      0.05     1 |     32.5   +0.0 |         +0.0 |    0.0    0.0    0.0    0.0 | +0.0
fixed      0.05    10 |     51.4  +18.9 |        +33.8 |   13.6    9.1    5.4    2.7 | +17.3
fixed      0.05    20 |     70.4  +38.0 |        +74.8 |   27.3   18.2   10.9    5.5 | +35.4
fixed      0.05    60 |    157.2 +124.7 |       +190.6 |   89.8   59.9   35.9   18.0 | +111.1
```

With batches of 20 stories, features are delivered 38 days later. With a payback time of 3 years (marked with `*`), this costs a benefit worth 18 person days:

```
lost benefit = planned effort / payback years * delay / 250 working days per year
             = 360 / 3 * 38.0 / 250 = 18.2 person days
```

The extra effort for rework is higher, 75 person days. The last column shows the delay if every single story already had a benefit.

**Regulatory project** (day on which everything is finished):

```
team     factor batch | median  95% safe | in time for day 90
fixed      0.05     1 |     44        49 | 100%
fixed      0.05    10 |     64        74 | 100%
fixed      0.05    20 |     86        99 | 79%
fixed      0.05    60 |    172       198 | 0%
```

`95% safe` is the first day by which at least 95 % of the runs are finished, i.e. 190 of 200. It is counted, not calculated from an assumed distribution. `in time` is the share of runs that meet the deadline.

**Keep in mind:**

- Only the defects are random in the simulation. Real projects also have wrong estimates, sick leave and changing requirements, so they need a larger reserve than `95% safe`.
- The payback time is an assumption. Compare several values.
- The composition of the team matters most. In a flexible team, the delay with batches of 20 stories shrinks from 38 to 10 days.

Section 2 of [analysis_agile_vs_waterfall.md](analysis_agile_vs_waterfall.md) (German) discusses the results in detail.

## CLI Usage

DevCycleSim provides a command-line interface (CLI) for running simulations. Here are the main options:

```bash
devcyclesim run [OPTIONS]
```

The word `run` is optional.

### Options

- `-d`, `--duration INTEGER`: Simulation duration in days (default: 14)
- `-r`, `--resource-plan TEXT`: People per phase for a period of days. Format: "start-end:spec,dev,test,rollout" (can be used multiple times). Days without a plan use 2,3,3,1
- `--resource-plans-file FILE`: JSON file with resource plans
- `-s`, `--stories-file FILE`: JSON file with user stories
- `-g`, `--generate-stories INTEGER`: Number of stories to generate
- `--seed INTEGER`: Random seed for reproducible results
- `-t`, `--output-format [text|json|csv]`: Output format (default: text)
- `-o`, `--output-file FILE`: Output file (default: stdout)
- `-v`, `--verbose`: Detailed output
- `-p`, `--plot / --no-plot`: Plot simulation results (default: on). Use `--no-plot` if you only need the numbers
- `--highlight-feature TEXT`: Feature ID to highlight in the plot (e.g. "FEATURE-1")
- `--batch-phases TEXT`: Comma-separated list of phases (spec,dev,test) that release their stories only when the whole feature is ready. See [Batching vs. Continuous Flow](#batching-vs-continuous-flow)
- `--rework-factor FLOAT`: How much rework grows per day of defect age (default: 0.05, i.e. one extra day per correction phase for every 20 days). See [The Cost of Rework](#the-cost-of-rework)
- `--rework-aging [all|origin]`: Which correction phases get more expensive with the age of a defect: `all` (default) or only the phase of `origin`, where the defect was made. See [The Cost of Rework](#the-cost-of-rework)

There is also a ```--help```feature

The analysis scripts in `examples/rework_costs/` and `examples/cost_of_delay/` have options of their own, such as `--payback-years` and `--deadline`. They are described in [The Cost of Rework](#the-cost-of-rework) and [The Cost of Delay](#comparing-both-kinds-of-projects).

Text output ends with a summary: total effort in person days, the share spent on rework, the mean age of defects when they are found, the duration, and the mean day on which a feature was delivered. A feature counts as delivered when its last story is finished; incomplete features are left out. See [The Cost of Delay](#the-cost-of-delay). JSON output contains the same figures under `summary`. Only rework triggered by a `defect_discovery_phase` counts as rework there; rework written into a story as ordinary tasks counts as normal work.

### Examples

1. Simple simulation with default values:

    ```bash
    devcyclesim run
    ```

2. Customized simulation with resource plan:

   ```bash
    devcyclesim run --duration 50 --resource-plan "1-25:3,4,2,1" --resource-plan "26-50:2,5,2,1"
   ```

3. Simulation with JSON files:

   ```bash
   devcyclesim run --resource-plans-file plans.json --stories-file stories.json
   ```

### JSON File Formats

#### Resource Plans (resource_plans.json)

```json
[
  {
    "start": 1,
    "end": 20,
    "resources": {
      "spec": 2,
      "dev": 3,
      "test": 2,
      "rollout": 1
    }
  },
  {
    "start": 21,
    "end": 40,
    "resources": {
      "spec": 1,
      "dev": 4,
      "test": 2,
      "rollout": 1
    }
  }
]
```

#### User Stories (stories.json)

Each story lists its work as tasks, in the order in which they are done:

```json
[
  {
    "id": "STORY-1",
    "feature_id": "FEATURE-1",
    "tasks": [
      {"phase": "spec", "count": 2},
      {"phase": "dev", "count": 3},
      {"phase": "test", "count": 2},
      {"phase": "rollout", "count": 1}
    ]
  },
  {
    "id": "STORY-2",
    "feature_id": "FEATURE-1",
    "tasks": [
      {"phase": "spec"},
      {"phase": "dev", "count": 2, "defect_discovery_phase": "test"},
      {"phase": "test"},
      {"phase": "rollout"}
    ]
  }
]
```

**Field explanations:**

- `id`: Unique identifier for the user story.
- `tasks`: List of task objects. Each object contains:
  - `phase`: Name of the phase (`spec`, `dev`, `test`, `rollout`).
  - `count`: (Optional, default 1) How many days this phase takes in a row (e.g., 3 development days).
  - `defect_discovery_phase`: (Optional) Gives the task a latent defect. Value is the phase name (e.g., `test`) where the defect will be discovered. Discovering a defect triggers the insertion of rework tasks. With a `count` above 1, each of these tasks contains a defect. See [The Cost of Rework](#the-cost-of-rework).
- `feature_id`: (Optional) The feature the story belongs to. With `--batch-phases`, all stories of a feature pass the gates together. Stories without a `feature_id` all belong to the same feature.
- `arrival_day` and `priority`: (Optional, default 1) Are read and have to be positive, but **currently have no effect** on the simulation. All stories are available from day 1 and are started in the order in which they appear in the file. To prefer a story, move it up in the file.

**Old format:** Earlier versions described a story with one number per phase (`"spec": 2, "dev": 5, ...`). This format is no longer supported. Stories without `tasks` are skipped with a warning.

#### Flexible order for error and rework modeling

Phases may appear several times and in any order. For example, after a test phase, another development and test phase can follow to realistically model bug fixes and rework:

```json
"tasks": [
  {"phase": "spec", "count": 2},
  {"phase": "dev", "count": 3},
  {"phase": "test", "count": 2},
  {"phase": "dev", "count": 1},   // Rework after a test failure
  {"phase": "test", "count": 1},  // Retest after rework
  {"phase": "rollout", "count": 1}
]
```

**Advantages:**

- The order of tasks can be chosen freely.
- Multiple passes through a phase are possible.
- Errors and rework can be modeled explicitly and realistically.

**Note:**
The simulation processes the tasks exactly in the order specified. For example, a bug found during testing can be represented by adding an extra development and test task before the story proceeds to rollout.

### Output Formats

1. Text (default):

    ```ascii
    Simulation Results:

    Day 1:
      Backlog: 3
      SPEC Input: 0
      SPEC WIP: 2
      SPEC Done: 0
      DEV Input: 0
      DEV WIP: 0
      DEV Done: 0
      TEST Input: 0
      TEST WIP: 0
      TEST Done: 0
      ROLLOUT Input: 0
      ROLLOUT WIP: 0
      ROLLOUT Done: 0
      Finished Stories: 0
    ```

2. JSON:

    ```json
    {
      "Day 1": {
        "Backlog": 3,
        "SPEC Input": 0,
        "SPEC WIP": 2,
        "SPEC Done": 0,
        "DEV Input": 0,
        "DEV WIP": 0,
        "DEV Done": 0,
        "TEST Input": 0,
        "TEST WIP": 0,
        "TEST Done": 0,
        "ROLLOUT Input": 0,
        "ROLLOUT WIP": 0,
        "ROLLOUT Done": 0,
        "Finished Stories": 0
      }
    }
    ```

3. CSV:

    ```ascii
    Day,Backlog,SPEC Input,SPEC WIP,SPEC Done,DEV Input,DEV WIP,DEV Done,TEST Input,TEST WIP,TEST Done,ROLLOUT Input,ROLLOUT WIP,ROLLOUT Done,Finished Stories
    1,3,0,2,0,0,0,0,0,0,0,0,0,0,0
    ```

### Notes

- Resource plans must not overlap in time
- If no resource plan is specified, default capacities are used:
  - SPEC: 2
  - DEV: 3
  - TEST: 3
  - ROLLOUT: 1
- The seed parameter enables reproducible simulations
- The verbose mode provides additional debug information

## Installation

### Prerequisites

- Python 3.8 or higher
- pip or uv (recommended) as package manager

### Installing dependencies

With `uv` (recommended):

```bash
uv pip install -r requirements.txt
```

Alternatively with `pip`:

```bash
pip install -r requirements.txt
```

### Graphical Output & Scrollbar Support (macOS)

To enable the interactive scrollable charts (Tkinter backend), you need to ensure `python-tk` is correctly linked to your Python installation.

**1. Install Xcode Command Line Tools**
Required for compiling Tkinter support.
```bash
xcode-select --install
```

**2. Install python-tk via Homebrew**
Install the Tkinter binding matching your Python version (e.g., 3.11).
```bash
brew install python-tk@3.11
```

**3. Troubleshooting Missing Scrollbars**
If you see warnings about Tkinter/TkAgg not being available:
1. Ensure you are running the simulation via the virtual environment python:
   ```bash
   ./.venv/bin/python -m devcyclesim.src.cli run ...
   ```
   Or use the provided helper script:
   ```bash
   ./run_sim.sh
   ```
2. If issues persist, reinstall matplotlib to force it to link against the newly installed Tkinter:
   ```bash
   .venv/bin/pip install --force-reinstall matplotlib
   ```

### Installing the package

Installation in development mode:

```bash
pip install -e .
```

The `-e` flag installs the package in "editable" mode, so changes to the code are immediately effective without needing to reinstall the package.

## Detailed Model

DevCycleSim is based on a model with four main components:

### UserStory

A UserStory represents a unit of work that flows through the process.

**Attributes:**

- `story_id`: Unique identifier
- `tasks`: Array of tasks representing work in different phases
- `arrival_day`, `priority`: Stored, but currently without effect on the simulation
- `status`: Current status (PENDING, IN_PROGRESS, PHASE_DONE, DONE)
- `current_task_index`: Index of the current task

### ProcessStep

A ProcessStep represents a phase in the development process.

**Attributes:**

- `name`: Name of the phase
- `phase`: Associated phase (SPEC, DEV, TEST, ROLLOUT)
- `capacity`: Current capacity
- `input_queue`: Queue for incoming stories
- `work_in_progress`: Stories being processed
- `done`: Completed stories

### ResourcePlan

A ResourcePlan defines capacities for a specific time period.

**Attributes:**

- `start_day`: First day of the plan
- `end_day`: Last day of the plan
- `specification_capacity`: Capacity for SPEC
- `development_capacity`: Capacity for DEV
- `testing_capacity`: Capacity for TEST
- `rollout_capacity`: Capacity for ROLLOUT

### Process

The Process controls the entire simulation flow.

**Attributes:**

- `simulation_days`: Number of days to simulate
- `backlog`: Array of stories in backlog
- `finished_work`: Array of completed stories
- `statistics`: List of process statistics
- `resource_plans`: List of resource plans
- Process steps: `spec_step`, `dev_step`, `test_step`, `rollout_step`
