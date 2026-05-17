#!/usr/bin/env bash
set -e

echo "Starting Business Data Automation Pipeline..."
python -m src.business_pipeline.pipeline
