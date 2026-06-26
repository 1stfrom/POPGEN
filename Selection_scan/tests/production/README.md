# Layer 3: Production Tests

Real lab data run records from UNL HCC Slurm pipelines.

## Purpose

Document that the full pipeline runs end-to-end on production-scale data with real Slurm job submission, dependency chains, and checkpoint reporting.

## Requirements

- UNL HCC access with Slurm
- Real lab VCF, population lists, and chromosome tables
- Hours of compute time

## Run Records

Each production run should be documented in `run_records/` with:

| Field | Description |
|-------|-------------|
| Date | When the run was executed |
| Dataset | Species, sample count, marker count |
| Slurm job IDs | From the submitted_jobs.tsv |
| Checkpoint summary | From the selection_scan_checkpoints.tsv |
| Wall time | Total elapsed time |
| Outcome | Success / failure with notes |
| Operator | Who ran it |

## Status

Partial. Maize temperate vs. tropical run exists but is not formally recorded here.
