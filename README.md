# Implied rows in branch and price for job-shop scheduling: results

Results of the computational experiments of the paper

> M. Felloussi and J. Dionísio. *Implied rows in branch and price for job-shop scheduling*. Submitted, 2026.

## Files

| File | Content |
|---|---|
| `results/runs.csv` | one line per instance and configuration (2982 runs) |
| `results/incumbents.csv` | every improvement of the incumbent, for the configurations whose primal integral is reported |
| `results/best_known.csv` | best known value of each instance over all our runs (including earlier ones) and whether it is proven optimal |
| `tables.py` | computes the main comparisons of the paper from `runs.csv` |

`python tables.py` (Python 3). Times and nodes are SGM1, over the instances that all the configurations of the comparison solve.

## Instances

There are 252 instances. The name of an instance, e.g. `5x10_25_incr_rand_-1_1.4`, gives in this order:

- the base instance: number of machines x number of jobs, followed by the upper end of the range of processing times where several exist (`5x10_25`, `5x10_50`, `5x10_100`, `7x7_50`, `7x7_100`; `6x6` and `8x8` have one range each);
- the power set of the machines: `incr`, `lowvar` or `sl`;
- the cost profile: `rand`, `randhighvar`, or the time-of-use profiles `tou12` and `tou1231`;
- the limit on the number of active machines minus the number of machines: `0`, `-1` or `-2`;
- the horizon factor: `1.2`, `1.4` or `1.6`.

## Setup of the experiments

Python 3.11, PySCIPOpt 5.5.0, SCIP 9.2.3, SoPlex 7.1.5 (modified to reseed its random bound perturbations at every solve) and Cython 3.2.4, on machines with two Intel Xeon Gold 5222 CPUs and 93 GB of available memory. The CPU frequency is fixed to 2.5 GHz in all runs.

## Configurations

All runs use one thread and a time limit of 3600 s. All reported times are in seconds.

| Name in the files | Description |
|---|---|
| `baseline` | baseline of the paper |
| `cg_red_disj`, `cg_red_disj_card` | baseline with the reduced master in column generation, for the disjunction rows, or the disjunction and cardinality rows |
| `sb_red_disj`, `sb_red_disj_card` | baseline with the reduced model in strong branching, same distinction |
| `dbb_bound_card` | `sb_red_disj_card` with the conflict-aware bound in the dedicated branch-and-bound (dB&B) at the root node |
| `old_LNS`, `new_LNS` | reduced model in strong branching, with the previous and the new large-neighborhood search (LNS). `old_LNS` repeats the runs of `sb_red_disj_card`, or of `sb_red_disj` when the limit equals the number of machines |
| `no_cuts` | `new_LNS` with the network form in strong branching and a faster implementation of the bookkeeping code |
| `3D`, `2D+1J`, `2C+1D` | `no_cuts` with one kind of three-row cuts |
| `baseline_devex`, `no_cuts_devex`, `final` | `baseline`, `no_cuts` and `2D+1J` with the devex rule and the faster implementation of the bookkeeping code |

The configurations with cardinality rows in the reduction, and `dbb_bound_card`, are run on the 168 instances whose limit is below the number of machines. `3D` is run on 126 instances and `2C+1D` on 84. The run of `baseline_devex` on `5x10_25_lowvar_tou12_0_1.2` was interrupted by a solver error and counts as not solved and without incumbent (no other config solves it).

## Columns of `runs.csv`

| Column | Meaning |
|---|---|
| `instance`, `base_dimension`, `size`, `cost_profile`, `power_set`, `horizon_factor` | features of the instance |
| `cardinality_bound`, `cardinality_bound_minus_machines` | limit on the number of active machines, and its difference with the number of machines |
| `configuration` | see above |
| `solved` | 1 if solved to optimality within the time limit |
| `final_incumbent`, `final_dual_bound`, `time_s`, `nodes` | state at the end of the run |
| `root_finished`, `solved_at_root`, `root_dual_bound` | root node; if it is not finished, the bound is the one at the time limit |
| `root_time_without_extra_call_s`, `extra_heuristic_call_at_root_s` | time of the root node, and of the additional heuristic call before the first separation round in the runs with cuts |
| `first_incumbent_time_s`, `first_incumbent_value`, `last_improvement_time_s` | incumbents |
| `sb_total_time_s`, `sb_lp_time_incl_first_lp_s`, `sb_evaluations` | strong branching: total time, time in linear programs, number of linear programs |
| `sb_first_call_s`, `sb_first_call_cut_by_limit` | first strong branching call at the root node, derived from the log, and 1 if the time limit interrupts it |
| `master_lp_time_s`, `master_lp_solves` | linear programs of column generation |
| `pricing_time_incl_separation_s`, `separation_time_s` | pricing and cut separation |
| `dbb_time_s`, `lns_time_s` | dedicated branch-and-bound and large-neighborhood search |
| `cuts_added` | number of cuts added |


## Changes since the conference version

The baseline is the algorithm of our [conference
paper](https://doi.org/10.1007/978-3-032-34519-6_7) (ISCO 2026), whose code is
available in [branchprice_jssp](https://github.com/marouane-f/branchprice_jssp). The corrections
to its text are listed in the [corrected version](https://hal.science/hal-05887375/document). The changes in the
implementation are listed below.

Corrections in the implementation:

- The indexing of the first time step (0 or 1) was incorrect, so the problem solved by the branch and price and the MIP (TI formulation) was not exactly the one stated.
- Reliability branching skipped some strong branching evaluations. The evaluation budget was counted over the whole tree so only a few candidates were evaluated below depth 2.
- Disabling propagation also disabled part of the strong branching evaluations. This only concerns the ablation study of the conference paper.
- Branching on start times contained an error. The conference paper reported it as ineffective for this reason.
- Dedicated branch-and-bound: the jobs were not processed by increasing number of schedules as intended, because positions in the pool were used as job indices. For the same reason, the lower bound at the first level was computed over the wrong jobs and could prune too early.
- Propagation: when an operation was forbidden at one time step and fixed at another, time steps that were still possible were also forbidden, which could cut off feasible solutions. This did not impact the benchmarked instances.
- Pseudo-costs: strong branching gains were not divided by the change of the branching variable, unlike the gains observed in the tree, and an infeasible strong branching evaluation counted as a zero gain.

Settings of the primal heuristics:

| | Conference version | This version |
|---|---|---|
| Calls before 1st incumbent | every node | at the root node, then every 5 nodes |
| Full calls after incumbent (whole pool) | every 50 nodes | every 50 nodes |
| Restricted calls after incumbent (RENS mode, schedules with positive LP value) | every 11 nodes | every 15 nodes |
| Partial solutions per LNS pass (before 1st incumbent) | 200 (300), cheapest | 1000 (2000), cheapest + sampled |
| Randomized pricing | root node only, no retry | also every 11 nodes until the 1st incumbent, at most 4 retries |

## Primal heuristics: calling schedule and parameters

- A full call of the dB&B searches the whole pool. A restricted call only searches the schedules with a positive value in the LP solution of the node. The dB&B is limited to 10^6 nodes per call.
- The call at the root node (B&P) is full. Before the 1st incumbent, every 10th call is full. After it, there is a full call every 50 nodes.
- With cuts, there is an additional call when column generation first converges at the root node.
- Outside the root node, a call is skipped unless the number of schedules of every job has grown by at least 10% since the last call.
- The scheduled calls stop once the incumbent has not improved for 300 consecutive nodes.
- LNS: run in the full calls. Each pass tries partial solutions missing one job, or two jobs, one after the other, and stops after 10 improvements. After 1st incumbent, it tries at most 1000 of the partial sols, the first 50% being the cheapest and the others sampled at regular intervals. Before 1st incumbent, it tries at most 2000, of which 25% are the cheapest. In that case, if the last improvement came from the i-th partial solution, the pass also stops after max(500, i/2) further ones without improvement.
- New LNS, in addition: at most 300 nodes in which a job has no compatible schedule, local search from the 20 cheapest solutions and from every new incumbent, and 1000 random destroy sets of three or four jobs.
- Randomized pricing: at most 4 retries, with the probabilities multiplied by 1.6 at each retry. With cuts, it is off from the first cut to the end of the root node.

## Contact

Marouane Felloussi, felloussi@zib.de