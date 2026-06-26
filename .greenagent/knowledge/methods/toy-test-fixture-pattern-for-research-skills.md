# Knowledge Entry: Toy Test Fixture Pattern for Research Skills

## Metadata

```yaml
id: kb-2026-06-26-toy-test-fixture-pattern
status: approved
scope: project-scoped
evidence_strength: moderate — 9/9 tests passing on Mac, clean-state reproducibility confirmed by Tester
proposed_by: learner
approved_by: JY
promoted_from:
  project: POPGEN
  date: 2026-06-26
  source_cycle: popgen-skill-architecture
provenance:
  implementation: Selection_scan/tests/toy/
  tester_evidence: plan/test/2026-06-26-skill-architecture-drift-report.md (T4)
  learner_review: plan/learn/2026-06-26-skill-architecture-cycle-review.md
contradicts: []
```

## Pattern

Layer 1 (toy) testing for research pipeline generators uses a three-step approach:

1. **Generate**: A Python script creates small simulated data fixtures (VCF, population lists, chromosome tables) with fixed seed for reproducibility
2. **Run**: A shell script invokes the pipeline generator on the fixtures
3. **Verify**: The shell script checks structural properties of the generated output (file existence, correct references, syntax validity) without requiring the full domain tool stack

## Directory Structure

```
{skill}/tests/toy/
├── README.md                    # What is tested, how to run
├── fixtures/
│   ├── generate_toy_data.py     # Deterministic fixture generator (fixed seed)
│   ├── toy.vcf                  # Small simulated VCF (<1 MB)
│   ├── pop_a.txt                # Population list A
│   ├── pop_b.txt                # Population list B
│   └── chr_length.txt           # Chromosome length table
├── expected/                    # Expected outputs for comparison (optional)
└── run_toy_tests.sh             # Test runner
```

## Key Properties

- Fixtures must be small enough to commit to git (<1 MB total, actual: 72 KB)
- Tests run on local Mac without Slurm, bcftools, plink, xpclr, or other domain tools
- Tests validate script generation correctness, not biological results
- Fixed random seed ensures reproducibility across runs
- Test runner reports PASS/FAIL per assertion and exits non-zero on any failure
- Fixture generator can regenerate fixtures from scratch (self-healing)

## What to Test

1. Generator exits successfully
2. All expected output scripts are created
3. Region and chromosome files have correct dimensions
4. Generated scripts reference the correct input files
5. Shell scripts pass `bash -n` syntax check
6. R scripts pass `parse()` syntax check (if Rscript available)
7. Dependency chain patterns present (e.g., Slurm `afterok`)

## Evidence

Selection-scan toy tests: 9/9 passing. Tester independently ran from clean state (fixtures deleted, regenerated, tests re-run) and confirmed all pass. Fixtures are 72 KB total.

## When To Use

When adding a new research skill to the POPGEN repo. Copy this pattern, replace the fixture generator with domain-appropriate simulated data, and adapt the test assertions to the new generator's expected outputs.
