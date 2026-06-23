#!/usr/bin/env bash
set -euo pipefail
echo "Starting Business Data Automation Pipeline..."

export PYTHONPATH="${PYTHONPATH:-}:src"
export MPLCONFIGDIR="${MPLCONFIGDIR:-.matplotlib-cache}"
python3 -m business_pipeline.cli run -v

echo "Opening Streamlit dashboard at http://localhost:8501 ..."
python3 -m streamlit run app/viewer.py \
  --server.port "${STREAMLIT_PORT:-8501}" \
  --server.address localhost
