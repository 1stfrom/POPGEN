# Publication Artifact Checklist: Selection Scan

Maps skill outputs to typical paper sections for a population-genetics selection scan study.

## Methods Section

| Required Information | Skill Output Source | Status |
|---------------------|-------------------|--------|
| Sample sizes (target and reference populations) | Preflight checkpoint: `pop_a_requested_samples`, `pop_b_requested_samples` | Produced |
| Samples matched in VCF | Preflight checkpoint: `pop_a_samples_in_vcf`, `pop_b_samples_in_vcf` | Produced |
| Total SNP count | Preflight checkpoint: `vcf_total_snp_records` | Produced |
| SNPs on scan chromosomes | Preflight checkpoint: `vcf_snp_records_on_scan_chromosomes` | Produced |
| XP-CLR window size and step | Report checkpoint: `xpclr_window_bp`, `xpclr_step_bp` | Produced |
| XP-CLR LD cutoff | Report checkpoint: `xpclr_ld_cutoff` | Produced |
| LD decay distance used | Report checkpoint: `ld_decay_bp_used` | Produced |
| Fst window size and step | Embedded in vcftools command | Produced (in script, not checkpoint) |
| Software versions | Slurm module names in scripts | Partial — module names recorded, not exact versions |
| Reference genome version | User-provided `--reference` flag | User responsibility |
| Quality filters (ANGSD) | Script parameters: `-minMapQ`, `-minQ`, `-minInd` | Produced |

## Results Section — Figures

| Figure | Skill Output | Status |
|--------|-------------|--------|
| Fst Manhattan plot | `fst_manhattan.png` from R script | Produced — needs resolution/font audit for publication |
| XP-CLR Manhattan plot | `xpclr_manhattan.png` from R script | Produced — needs resolution/font audit for publication |
| PCA plot | ANGSD covariance matrix or PLINK PCA | Not produced — user must plot from eigenvectors |
| Nucleotide diversity (pi) track | vcftools windowed pi output | Raw data produced, no plot generated |

## Results Section — Tables

| Table | Skill Output | Status |
|-------|-------------|--------|
| Top candidate regions (XP-CLR) | Merged XP-CLR file, sortable by score | Raw data available, no top-N extraction |
| Top candidate regions (Fst) | Windowed Fst file, sortable by WEIGHTED_FST | Raw data available, no top-N extraction |
| Cross-method overlap | — | Not produced — no automated overlap analysis |
| Per-chromosome summary statistics | — | Not produced |

## Supplementary Materials

| Item | Skill Output | Status |
|------|-------------|--------|
| Full scan parameters | `preflight_checkpoints.tsv` + `selection_scan_checkpoints.tsv` | Produced |
| QC metrics (missingness, MAF, HWE) | PLINK output files | Produced but not summarized |
| Full XP-CLR results | `merged_xpclr.txt` | Produced |
| Full Fst results | `.windowed.weir.fst` | Produced |
| Sample classification | Population list files | User-provided, not generated |

## Gaps to Address in Future DBTL Cycles

1. **Top-N candidate table**: Extract top 1% XP-CLR and Fst windows with gene annotations
2. **Cross-method overlap**: Identify regions that are top candidates in both XP-CLR and Fst
3. **Pi/diversity track plot**: Generate nucleotide diversity Manhattan plot alongside Fst and XP-CLR
4. **PCA plot generation**: Automate PCA plotting from PLINK or ANGSD eigenvectors
5. **Software version capture**: Record exact software versions (not just module names) in checkpoint report
6. **Figure quality**: Audit font sizes, DPI, color schemes for journal submission standards
7. **Per-chromosome summary**: Table of per-chromosome SNP counts, mean Fst, mean XP-CLR
