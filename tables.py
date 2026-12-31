"""Main comparisons of the paper, from results/runs.csv

    run with python tables.py
"""
import csv
import math
import os

HERE = os.path.dirname(os.path.abspath(__file__))
RUNS = {}
with open(os.path.join(HERE, "results", "runs.csv"), newline="") as file:
    for row in csv.DictReader(file):
        RUNS.setdefault(row["configuration"], {})[row["instance"]] = row

SIZES = ("small", "medium", "large")
COSTS = ("rand", "randhighvar", "tou12", "tou1231")


def value(row, column):
    return float(row[column]) if row[column] else None


def mean(values, shift=1.0):
    """Shifted geometric mean"""
    if not values:
        return float("nan")
    return math.exp(sum(math.log(v + shift) for v in values) / len(values)) - shift


def gap(row):
    """Final gap (%)"""
    primal, dual = value(row, "final_incumbent"), value(row, "final_dual_bound")
    return 100 * (primal - dual) / dual


def compare(title, configurations, blocks):
    """Averages over all-optimal intersections"""
    print(f"\n{title}")
    print(f"{'':12s} {'configuration':18s} {'inst':>4s} {'opt':>4s} {'feas':>4s} {'time':>8s} {'nodes':>7s} {'(n)':>6s}")
    common = set.intersection(*(set(RUNS[c]) for c in configurations))
    for name, keep in blocks:
        instances = [i for i in common if keep(RUNS[configurations[0]][i])]
        solved = [i for i in instances if all(RUNS[c][i]["solved"] == "1" for c in configurations)]
        for c in configurations:
            rows = [RUNS[c][i] for i in instances]
            print(f"{name:12s} {c:18s} {len(rows):4d} {sum(r['solved'] == '1' for r in rows):4d} "
                  f"{sum(r['final_incumbent'] != '' for r in rows):4d} "
                  f"{mean([value(RUNS[c][i], 'time_s') for i in solved]):8.1f} "
                  f"{mean([value(RUNS[c][i], 'nodes') for i in solved]):7.1f} {f'({len(solved)})':>6s}")


ALL = [("all", lambda r: True)]
BY_SIZE = [(s, lambda r, s=s: r["size"] == s) for s in SIZES]
BY_COST = [(c, lambda r, c=c: r["cost_profile"] == c) for c in COSTS]


def network_form():
    """Root strong branching, original (new_LNS) and network form (no_cuts)."""
    print("\nStrong branching at the root node, original and network form")
    print(f"{'profile':12s} {'omega':>5s} {'inst':>4s} {'compl.':>7s} {'time':>7s} {'compl.':>7s} {'time':>7s} {'ratio':>6s}")
    first, second = RUNS["new_LNS"], RUNS["no_cuts"]
    reached = [i for i in first if first[i]["sb_first_call_s"] and second[i]["sb_first_call_s"]]
    done = lambda row: row["sb_first_call_cut_by_limit"] != "1"
    for profile, prefix in (("time-of-use", "tou"), ("random", "rand")):
        for omega in ("1.2", "1.4", "1.6"):
            group = [i for i in reached if first[i]["cost_profile"].startswith(prefix)
                     and first[i]["horizon_factor"] == omega]
            both = [i for i in group if done(first[i]) and done(second[i])]
            a = mean([value(first[i], "sb_first_call_s") for i in both])
            b = mean([value(second[i], "sb_first_call_s") for i in both])
            print(f"{profile:12s} {omega:>5s} {len(group):4d} {sum(done(first[i]) for i in group):7d} {a:7.1f} "
                  f"{sum(done(second[i]) for i in group):7d} {b:7.1f} {b / a:6.2f}")


if __name__ == "__main__":
    compare("Baseline", ["baseline"], BY_SIZE + BY_COST + ALL)
    compare("Reduced master in column generation", ["baseline", "cg_red_disj"], ALL)
    compare("  with cardinality rows", ["baseline", "cg_red_disj", "cg_red_disj_card"], ALL)
    compare("Reduced model in strong branching", ["baseline", "sb_red_disj"], ALL)
    compare("  with cardinality rows", ["baseline", "sb_red_disj", "sb_red_disj_card"], ALL)
    network_form()
    compare("Large-neighborhood search", ["old_LNS", "new_LNS"], ALL)
    compare("Cuts, subset of 126 instances", ["no_cuts", "3D", "2D+1J"], ALL)
    compare("Cuts, instances of this subset with cardinality rows", ["no_cuts", "2D+1J", "2C+1D"], ALL)
    compare("Cuts, all instances", ["no_cuts", "2D+1J"], ALL)
    compare("Final algorithm and baseline", ["baseline_devex", "final"], BY_SIZE + BY_COST + ALL)
