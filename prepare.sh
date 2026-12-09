#!/bin/sh
# Creates run/ with data files and all scripts side by side (the scripts import each other by name).
mkdir -p run && cp data/*.m src/*.py src_v4/*.py run/ && cp results/landscape_*.npz run/ && echo "now: cd run"
