#!/usr/bin/env bash
set -euo pipefail
echo "Starting Business Data Automation Pipeline..."

python -m business_pipeline.cli run -v