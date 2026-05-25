#!/bin/bash
set -e
cd "$(dirname "$0")/.."
export PYTHONPATH="$(pwd)"
./.venv/bin/python -m scripts._smoke_test
