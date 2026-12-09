# Exact optima expose irreproducible results in distribution network reconfiguration: code and data

This repository contains the code and data for the paper
"Exact optima expose irreproducible results in distribution network reconfiguration"
by P. Sundaravadivel, S. Supriya, R. Augustian Isaac and K. Rajalakshmi.

It regenerates every number, table and figure in the paper. Only open-source software is used.

## What is included
- **Exact optima:** exhaustive enumeration of every radial layout of the 16-, 33- and 69-bus feeders (190, 50,751 and 407,924 layouts) with a convergence-checked backward/forward sweep.
- **Reproducibility audit:** re-simulation of 28 published results from eight sources.
- **Benchmark:** eight optimisers (GA, PSO, DE, SHADE, GWO, GTO, IGTOA, LLS) under a common radiality-preserving loop encoding, equal budgets and 30 seeds, with all raw run records.
- **Extensions:** voltage-constrained optima, alternative branch numberings, a mixed-integer SOCP model (SCIP) and a 118-bus feeder.

## Layout
- `data/`: MATPOWER feeders case16ci, case33bw, case69 (five tie branches added in `src/feeders.py`) and case118zh.
- `src/`: core code. Power flow and radiality checker (`dnr.py`), feeders, enumeration (`landscape.py`), audit (`audit_all.py`, `audit_detail.py`), optimisers (`algos.py`), benchmark runners (`run.py`, `run2.py`, `popsens.py`), statistics (`stats.py`), convergence check (`conv_check.py`) and figures.
- `src_v4/`: additional experiments.
  - `constrained_optima.py`: exact optima at V_min 0.90/0.93/0.94/0.95 p.u. from the saved enumeration.
  - `altnum.py`: re-tests the non-radial and mismatch audit verdicts under 121 alternative branch numberings.
  - `misocp.py`, `misocp_ws.py`: mixed-integer SOCP (branch flow model, SCIP), cold and warm-started.
  - `algos_v4.py`: integer-coded GA, tabu search and LLS started from the base configuration.
  - `run_v4.py`, `run_v4b.py`: runners with power-flow counters, wall-clock time and best-so-far traces.
  - `pf_to_hit.py`, `stats_v4.py`, `fig10_v4.py`, `compute_nums.py`, `sld_v2.py`: timing, statistics, figures and the collected numbers (`results/v4/nums.json`).
- `results/`: raw run records (jsonl), summaries and saved loss landscapes. `results/v4/` holds the additional runs.

## Reproduce
```
pip install -r requirements.txt
./prepare.sh && cd run
python landscape.py                  # exact optima and loss landscapes (16/33/69-bus)
python audit_all.py                  # audit table
BUDGET=high python run.py 16,33,69 30 GA,PSO,DE,SHADE,GWO,GTO,IGTOA,LLS results_high.jsonl
python stats.py                      # statistics tables; python stats_v4.py out.json for the tie-broken rule
python constrained_optima.py         # voltage-constrained optima
python altnum.py altnum.json         # alternative branch numberings
python run_v4.py results_v4.jsonl    # counters and path-ordered loops (1,440 runs, about 20 CPU-minutes)
python run_v4b.py results_v4b.jsonl '<spec json>' 4   # spec in results/v4/README_runs.txt
python misocp.py misocp_33.json 33 600   # MISOCP check; use 118 for the large feeder
```
Every run is deterministic: the random generator is `numpy.random.default_rng(1000*seed + 7)`, with seeds 0–29.

## Citation
Please cite the paper and this repository (see `CITATION.cff`). The DOI of this archive is given on its Zenodo page.

## License
MIT (see `LICENSE`). The MATPOWER feeder files keep their original licence (BSD 3-clause, MATPOWER project).
