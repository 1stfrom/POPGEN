#!/bin/bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/../../.." && pwd)"
FIXTURES_DIR="$SCRIPT_DIR/fixtures"
EXPECTED_DIR="$SCRIPT_DIR/expected"
GENERATOR="$REPO_ROOT/Selection_scan/Claude/run-selection-scan/scripts/render_selection_scan_pipeline.py"
OUTDIR="$SCRIPT_DIR/toy_run_output"

PASS=0
FAIL=0
TOTAL=0

report() {
  TOTAL=$((TOTAL + 1))
  if [ "$1" = "PASS" ]; then
    PASS=$((PASS + 1))
    printf "  PASS: %s\n" "$2"
  else
    FAIL=$((FAIL + 1))
    printf "  FAIL: %s\n" "$2"
  fi
}

echo "=== Layer 1: Toy Tests for Selection Scan ==="
echo ""

# Step 0: Generate fixtures if they don't exist
if [ ! -f "$FIXTURES_DIR/toy.vcf" ]; then
  echo "Generating toy fixtures..."
  python3 "$FIXTURES_DIR/generate_toy_data.py"
fi

# Step 1: Clean previous output
rm -rf "$OUTDIR"

# Step 2: Run the generator
echo "Running generator..."
python3 "$GENERATOR" \
  --outdir "$OUTDIR" \
  --prefix toy_scan \
  --vcf "$FIXTURES_DIR/toy.vcf" \
  --pop-a "$FIXTURES_DIR/pop_a.txt" \
  --pop-b "$FIXTURES_DIR/pop_b.txt" \
  --chr-len-file "$FIXTURES_DIR/chr_length.txt" \
  --chromosomes 1-2 \
  --window 25000 \
  --step 5000 \
  --xpclr-chunk-size 2500000 \
  --force > /dev/null 2>&1

GENERATOR_EXIT=$?
if [ $GENERATOR_EXIT -eq 0 ]; then
  report "PASS" "Generator exits successfully"
else
  report "FAIL" "Generator exited with code $GENERATOR_EXIT"
fi

# Step 3: Check all 10 expected scripts exist
EXPECTED_SCRIPTS=(
  "00_preflight_checkpoints.sh"
  "01_prepare_bams.sh"
  "02_angsd_diversity_pca.sh"
  "03_vcf_stats.sh"
  "04_xpclr_array.sh"
  "05_merge_xpclr.sh"
  "06_plot_selection_scan.R"
  "07_plot_selection_scan.sh"
  "08_report_checkpoints.sh"
  "09_submit_jobs.sh"
)

ALL_SCRIPTS_EXIST=true
for script in "${EXPECTED_SCRIPTS[@]}"; do
  if [ ! -f "$OUTDIR/scripts/$script" ]; then
    report "FAIL" "Missing script: $script"
    ALL_SCRIPTS_EXIST=false
  fi
done
if [ "$ALL_SCRIPTS_EXIST" = true ]; then
  report "PASS" "All 10 expected scripts generated"
fi

# Step 4: Check XP-CLR regions file
if [ -f "$OUTDIR/xpclr_regions.tsv" ]; then
  REGION_COUNT=$(awk 'NF { n++ } END { print n+0 }' "$OUTDIR/xpclr_regions.tsv")
  if [ "$REGION_COUNT" -gt 0 ]; then
    report "PASS" "XP-CLR regions file has $REGION_COUNT regions"
  else
    report "FAIL" "XP-CLR regions file is empty"
  fi
else
  report "FAIL" "XP-CLR regions file not generated"
fi

# Step 5: Check XP-CLR chromosomes file
if [ -f "$OUTDIR/xpclr_chromosomes.txt" ]; then
  CHR_COUNT=$(awk 'NF { n++ } END { print n+0 }' "$OUTDIR/xpclr_chromosomes.txt")
  if [ "$CHR_COUNT" -eq 2 ]; then
    report "PASS" "XP-CLR chromosomes file has 2 chromosomes"
  else
    report "FAIL" "Expected 2 chromosomes, got $CHR_COUNT"
  fi
else
  report "FAIL" "XP-CLR chromosomes file not generated"
fi

# Step 6: Check preflight script references correct population files
if grep -q "pop_a.txt" "$OUTDIR/scripts/00_preflight_checkpoints.sh"; then
  report "PASS" "Preflight references pop_a.txt"
else
  report "FAIL" "Preflight does not reference pop_a.txt"
fi

if grep -q "pop_b.txt" "$OUTDIR/scripts/00_preflight_checkpoints.sh"; then
  report "PASS" "Preflight references pop_b.txt"
else
  report "FAIL" "Preflight does not reference pop_b.txt"
fi

# Step 7: Check R plot script is syntactically valid
if command -v Rscript >/dev/null 2>&1; then
  if Rscript -e "parse('$OUTDIR/scripts/06_plot_selection_scan.R')" > /dev/null 2>&1; then
    report "PASS" "R plotting script parses without syntax errors"
  else
    report "FAIL" "R plotting script has syntax errors"
  fi
else
  echo "  SKIP: Rscript not available, skipping R syntax check"
fi

# Step 8: Check shell scripts have valid bash syntax
SYNTAX_OK=true
for script in "${EXPECTED_SCRIPTS[@]}"; do
  if [[ "$script" == *.sh ]] && [ -f "$OUTDIR/scripts/$script" ]; then
    if ! bash -n "$OUTDIR/scripts/$script" 2>/dev/null; then
      report "FAIL" "Bash syntax error in $script"
      SYNTAX_OK=false
    fi
  fi
done
if [ "$SYNTAX_OK" = true ]; then
  report "PASS" "All shell scripts pass bash -n syntax check"
fi

# Step 9: Check submit helper references dependency chain
if grep -q "afterok" "$OUTDIR/scripts/09_submit_jobs.sh"; then
  report "PASS" "Submit helper uses Slurm dependency chain"
else
  report "FAIL" "Submit helper missing Slurm dependency chain"
fi

# Clean up
rm -rf "$OUTDIR"

echo ""
echo "=== Results: $PASS/$TOTAL passed, $FAIL failed ==="

if [ "$FAIL" -gt 0 ]; then
  exit 1
fi
