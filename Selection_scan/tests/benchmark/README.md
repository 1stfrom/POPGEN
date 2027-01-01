# Layer 2: Benchmark Tests

Known-answer public datasets for validating that the selection-scan pipeline produces scientifically meaningful results.

## Purpose

Verify that when the full pipeline runs on a published dataset with known selection signals, the top XP-CLR and Fst windows overlap expected candidate regions.

## Requirements

- Full tool stack: bcftools, plink, vcftools, xpclr, R
- Runs in under 30 minutes locally or on HCC
- Known-answer datasets downloaded separately (not committed to git)

## Candidate Datasets

| Dataset | Species | Known Signals | Reference |
|---------|---------|---------------|-----------|
| HapMap 3.2.1 maize | Maize | Domestication genes (tb1, tga1, su1) | Hufford et al. 2012 |
| Sorghum Association Panel | Sorghum | Height, maturity loci (Dw1-3, Ma1-6) | Morris et al. 2013 |

## Pass/Fail Criteria

- Top 1% XP-CLR windows must overlap at least one known selected region
- Fst Manhattan plot shows elevated signal in known domestication/selection regions
- Checkpoint report sample counts match expected values
- No script errors or missing output files

## Status

Not yet implemented. Requires:
1. Selection of specific benchmark VCF subsets
2. Definition of expected candidate regions with genomic coordinates
3. Automated overlap calculation script
