#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
mkdir -p logs outputs/figures outputs/tables data/processed
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
PYTHONPATH="$ROOT/src" uv run --no-sync python -m chernobyl.pipeline 2>&1 | tee "logs/analysis.log"
