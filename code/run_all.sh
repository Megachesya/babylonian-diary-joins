#!/usr/bin/env bash
# SPDX-License-Identifier: MIT | Copyright (c) 2026 Megachesya
# Run the whole pipeline and its controls. Usage: bash code/run_all.sh [threads, default 4]
# Python with the packages of requirements.txt must be active (or set PYTHON=/path/to/python).
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
THREADS="${1:-4}"
PY="${PYTHON:-python3}"
export DJ_THREADS="$THREADS" NUMBA_NUM_THREADS="$THREADS"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
mkdir -p "$HERE/../output"
START=$(date +%s)
echo "threads: $THREADS; CPUs in the machine: $(getconf _NPROCESSORS_ONLN)"
step() {
    echo
    echo "=== $1"
    local t0; t0=$(date +%s)
    "$PY" "$HERE/$2"
    echo "--- step time: $(( $(date +%s) - t0 )) s"
}
step "a) sky table 721-41 BC"                      sky_table.py
step "b) month posteriors of every fragment"       month_posteriors.py
step "c) text seam scores, all pairs, all shifts"  text_seams.py
step "d) combined ranking (sky + text)"            rank_pairs.py
step "f1) line-by-line dating of candidate pairs"  line_dating.py
step "f2) sky across the break"                    across_break.py
step "g) narrative order"                          narrative_order.py
step "e) proposed joins in the rankings"           check_known.py
step "h) controls"                                 control_artificial_breaks.py
step "i) written distances against the sky"         check_sky.py
step "blind sheet"                                 make_blind_sheet.py
echo
echo "total wall time: $(( $(date +%s) - START )) s with $THREADS threads"
