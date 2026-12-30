#!/bin/bash
set -euo pipefail
export PATH="/opt/homebrew/bin:$PATH"
export PYTHONDONTWRITEBYTECODE=1
cd -- "$(dirname -- "$0")"
if [[ $# -eq 0 ]]; then
    printf '%s\n' "usage: bash experiments/run-twice.sh EXPERIMENT [EXPERIMENT ...]" >&2
    exit 2
fi

for experiment in "$@"; do
    first="$(python3 "$experiment/run.py")"
    second="$(python3 "$experiment/run.py")"
    if [[ "$first" != "$second" ]]; then
        diff -u <(printf '%s\n' "$first") <(printf '%s\n' "$second")
        exit 1
    fi
    printf '%s\n%s\n' "=== $experiment (2 identical runs) ===" "$first"
done
