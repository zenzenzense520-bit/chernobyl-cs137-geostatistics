#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
uv python install 3.11
if [[ ! -x .venv/Scripts/python.exe ]]; then
    uv venv --python 3.11 .venv
fi
uv lock
uv sync --frozen
mkdir -p logs outputs/figures outputs/tables data/processed
PYTHONPATH="$ROOT/src" uv run --no-sync python -c "import numpy, pandas, scipy, matplotlib, skgstat, pykrige, gstools; print('分析环境核验通过')"
