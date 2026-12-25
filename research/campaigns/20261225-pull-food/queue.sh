#!/bin/bash
# queue.sh PLAN GROUP JOBS
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1; exec python3 -W ignore go.py "$1" "$2" "$3"
