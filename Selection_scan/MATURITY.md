# Maturity Assessment: Selection Scan

## Current Status

| Axis | Level | Detail |
|------|-------|--------|
| Maturity Tier | T1: PROTOTYPE | Working code, tested on one maize dataset |
| Adoption Ring | R0: DEVELOPER | Author-only usage so far |
| Test Coverage | None formal | No structured test layers yet |

## Evidence for Current Tier

- SKILL.md exists for both Claude Code and Codex platforms
- Python generator (`render_selection_scan_pipeline.py`, 880 lines) produces 10 Slurm script templates
- Tested on maize temperate vs. tropical dataset (HapMap 3.2.1, AGPv5, chromosomes 1-10)
- Pipeline runs end-to-end on UNL HCC: preflight → VCF stats → Fst → XP-CLR array → merge → plot → report
- Checkpoint reporting validates sample counts, SNP counts, and scan parameters

## Species Tested

| Species | Dataset | Status |
|---------|---------|--------|
| Maize (Zea mays) | HapMap 3.2.1, temperate vs. tropical | Completed |
| Sorghum (Sorghum bicolor) | — | Not tested |

## Test Layer Status

| Layer | Status | Notes |
|-------|--------|-------|
| Toy | Built — 9/9 passing | Simulated VCF, 500 SNPs, 2 chroms, 20 samples, runs on Mac |
| Benchmark | Not built | Need known-answer published dataset |
| Production | Partial | Maize run exists but not formally recorded |
| Adversarial | Not built | No edge case tests |

## Promotion Requirements for T2: VALIDATED

- [x] Toy test layer passes (simulated data, runs locally on Mac)
- [ ] Benchmark test layer passes (known-answer public dataset)
- [ ] Production run attempted on sorghum dataset on HCC
- [ ] At least 2 lab members have installed and run the skill
- [ ] User guide written with installation + example
- [ ] MATURITY.md updated with evidence

## Promotion Requirements for T3: REVIEWED

- [ ] All T2 requirements met
- [ ] Production test layer passes on both maize and sorghum
- [ ] Adversarial edge cases documented and tested
- [ ] Domain expert completes structured review checklist
- [ ] Review checklist submitted as GitHub PR
- [ ] At least one external (non-lab) user has run the skill

## History

| Date | Event |
|------|-------|
| 2026-06-26 | Initial maturity assessment: T1 PROTOTYPE, R0 DEVELOPER |
