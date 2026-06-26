# Domain Expert Review Checklist: Selection Scan Skill

## Reviewer Information

| Field | Value |
|-------|-------|
| Reviewer name | |
| Affiliation | |
| Expertise area | |
| Review date | |
| Skill version / commit | |

## Instructions

Fill in each section below. For yes/no questions, mark `[x]` for yes or `[ ]` for no. Add comments in the Notes field. Submit this completed checklist as a GitHub PR to `Selection_scan/review/`.

---

## 1. Scientific Validity

- [ ] The statistical methods used (XP-CLR, Weir-Cockerham Fst, ANGSD theta/pi) are appropriate for detecting selection signals
- [ ] The default comparison framework (target vs. reference population) is correctly implemented
- [ ] SamplesA as object/target and SamplesB as reference is clearly documented and consistent
- [ ] The folded SFS approach for ANGSD is appropriate when ancestral states are unavailable

Notes:

## 2. Statistical Methods and Parameters

- [ ] Default XP-CLR window size (25 kb) and step size (5 kb) are reasonable for grass crop genomes
- [ ] The LD-informed auto-windowing formula is scientifically justified
- [ ] XP-CLR `--ld` cutoff (0.7 default) is appropriate and clearly distinguished from physical LD decay distance
- [ ] Default min/max SNPs (200) are reasonable for typical grass crop marker densities
- [ ] The 99th percentile threshold for Manhattan plots is a reasonable default for identifying candidate regions
- [ ] The MAF filtering threshold is appropriate for the study design and population sample sizes

Notes:

## 3. Parameter Defaults

- [ ] ANGSD quality filters (`-minMapQ 30`, `-minQ 20`) are appropriate defaults
- [ ] PLINK pruning parameters (`--indep-pairwise 100 10 0.1`) are reasonable
- [ ] Slurm resource defaults (32G memory, 24h wall time, 4 threads) are adequate for typical grass crop datasets
- [ ] The 7 Mb outer XP-CLR chunk size is justified for chromosome-array execution

Notes:

## 4. Output Interpretation

- [ ] Checkpoint reports include sufficient information for methods-section reporting
- [ ] Manhattan plot axes, labels, and threshold lines are publication-appropriate
- [ ] Negative Fst clamping to zero is handled as a post-processing choice with raw values preserved
- [ ] The skill does NOT make biological interpretations (correctly left to the researcher)

Notes:

## 5. Species Applicability

- [ ] The pipeline generalizes to at least two grass crop species (e.g., maize and sorghum)
- [ ] Chromosome naming conventions are flexible enough for different reference genomes
- [ ] Window sizes and parameters can be adjusted for different genome sizes and LD patterns
- [ ] No hard-coded species-specific assumptions exist in the generator

Notes:

## 6. Edge Cases and Robustness

- [ ] Sample ID mismatches between population lists and VCF are detected and reported
- [ ] Missing or empty input files produce clear error messages
- [ ] Low-SNP windows are reported rather than silently dropped
- [ ] The pipeline handles both `.vcf` and `.vcf.gz` inputs correctly

Notes:

## 7. Reproducibility

- [ ] All scan parameters are recorded in checkpoint reports
- [ ] Raw outputs are preserved alongside summarized results
- [ ] The generator script is deterministic (same inputs → same scripts)
- [ ] Software versions can be tracked through Slurm module specifications

Notes:

---

## Overall Verdict

- [ ] **APPROVE** — skill is scientifically valid and ready for broader use
- [ ] **APPROVE WITH CHANGES** — valid with minor corrections needed (list below)
- [ ] **REQUEST REVISION** — significant issues must be addressed before approval

### Required Changes (if applicable)

1.

### Additional Comments
