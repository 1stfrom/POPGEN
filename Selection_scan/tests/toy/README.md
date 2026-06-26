# Layer 1: Toy Tests

Simulated small-scale data for fast validation of the selection-scan pipeline generator.

## Purpose

Verify that `render_selection_scan_pipeline.py` produces valid, well-formed Slurm scripts and that preflight checkpoint logic is correct. These tests validate script generation, not biological results.

## Requirements

- Python 3.8+
- No Slurm required (runs on local Mac or any Unix-like system)
- Runs in under 60 seconds

## Fixtures

| File | Description |
|------|-------------|
| `fixtures/toy.vcf` | Simulated VCF, ~500 SNPs, 2 chromosomes, 20 samples |
| `fixtures/pop_a.txt` | 10 genotype IDs for target/object population |
| `fixtures/pop_b.txt` | 10 genotype IDs for reference/comparison population |
| `fixtures/chr_length.txt` | Chromosome lengths for 2 simulated chromosomes |

## What is tested

1. Generator runs without error and produces all 10 expected scripts
2. Generated scripts contain correct paths, sample file references, and chromosome info
3. Preflight checkpoint values match fixture dimensions (sample counts, chromosome count)
4. XP-CLR region file has correct chromosome entries
5. R plotting script is syntactically valid

## How to run

```bash
bash Selection_scan/tests/toy/run_toy_tests.sh
```

Or from the repo root:

```bash
bash Selection_scan/tests/run_tests.sh
```
