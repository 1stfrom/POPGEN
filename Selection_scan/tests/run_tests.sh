#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
LAYER="${1:-toy}"

case "$LAYER" in
  toy)
    echo "Running Layer 1: Toy tests"
    bash "$SCRIPT_DIR/toy/run_toy_tests.sh"
    ;;
  benchmark)
    echo "Layer 2: Benchmark tests"
    if [ -f "$SCRIPT_DIR/benchmark/run_benchmark_tests.sh" ]; then
      bash "$SCRIPT_DIR/benchmark/run_benchmark_tests.sh"
    else
      echo "Benchmark tests not yet implemented. See benchmark/README.md for requirements."
      exit 1
    fi
    ;;
  production)
    echo "Layer 3: Production tests"
    echo "Production tests require UNL HCC access and are documented as run records."
    echo "See production/README.md and production/run_records/"
    exit 1
    ;;
  adversarial)
    echo "Layer 4: Adversarial tests"
    if [ -f "$SCRIPT_DIR/adversarial/run_adversarial_tests.sh" ]; then
      bash "$SCRIPT_DIR/adversarial/run_adversarial_tests.sh"
    else
      echo "Adversarial tests not yet implemented. See adversarial/README.md for case definitions."
      exit 1
    fi
    ;;
  all)
    echo "Running all available test layers..."
    bash "$SCRIPT_DIR/toy/run_toy_tests.sh"
    ;;
  *)
    echo "Usage: $0 [toy|benchmark|production|adversarial|all]"
    echo "  Default: toy"
    exit 1
    ;;
esac
