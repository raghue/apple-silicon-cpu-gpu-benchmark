#!/bin/bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
ITERATIONS="${ITERATIONS:-3}"
WARMUPS="${WARMUPS:-1}"

cd "$ROOT"
echo "CPU benchmark"
go run ./cpu -iterations "$ITERATIONS" -warmups "$WARMUPS"
echo
echo "GPU benchmark"
go run ./gpu -iterations "$ITERATIONS" -warmups "$WARMUPS"
