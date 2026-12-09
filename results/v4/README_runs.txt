Revision (v4) run records. All runs: Python 3, numpy, BFS power flow of src/dnr.py.

results_v4.jsonl        1,440 runs: 8 methods x 3 feeders (16/33/69) x 30 seeds x 2 loop orderings
                        (sorted = original number order, path = order along the cycle), high budget
                        (300 / 5,000 / 15,000 evaluations). Fields include best, first_hit, uf (radiality
                        checks), pf (power flows), sec. Sorted mode reproduces results_high.jsonl exactly.
                        Script: src_v4/run_v4.py
results_v4b_part1.jsonl, results_v4b.jsonl
                        Discrete methods IGA and TS on 16/33/69 (both budgets) and all methods on the
                        118-bus feeder (case118zh), 30 seeds, 30,000 evaluations, with best-so-far traces.
                        Script: src_v4/run_v4b.py (methods in src_v4/algos_v4.py)
results_v4c.jsonl       LLS-B (LLS started from the base configuration), 210 runs. Script: src_v4/run_v4b.py
pf_to_hit.json          Power flows and wall-clock to first hit of the optimum. Script: src_v4/pf_to_hit.py
altnum.json             Audit verdicts under 121 alternative branch numberings. Script: src_v4/altnum.py
tests_v4.json           Friedman / Holm-Wilcoxon / A12 with tie-break by evaluations. Script: src_v4/stats_v4.py
constrained_optima.json Optima under minimum-voltage limits 0.90-0.95 p.u. Script: src_v4/constrained_optima.py
misocp_16_69.json, misocp_33.json
                        Branch-flow MISOCP (SCIP 10 via PySCIPOpt) on the small feeders: reproduces the
                        enumerated optima. Script: src_v4/misocp.py
misocp_118.json         118-bus, from scratch, 5,400 s limit: time limit reached, incumbent 885.68 kW,
                        lower bound 752.49 kW. Script: src_v4/misocp.py
misocp_118_ws.json      118-bus, warm start from the best metaheuristic layout, 4,200 s limit: time limit
                        reached, incumbent 869.73 kW, lower bound 746.76 kW. Script: src_v4/misocp_ws.py
                        => optimum lies in [752.49, 869.73] kW (gap 13.5%); not proved optimal.
nums.json               All numbers used in the v4 text/tables. Script: src_v4/compute_nums.py
fig10_conv_ecdf.*       Figure 10. Script: src_v4/fig10_v4.py
