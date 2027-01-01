# Layer 4: Adversarial Tests

Edge cases and failure modes that a robust selection-scan skill should handle gracefully.

## Purpose

Document and eventually automate tests for inputs that should produce clear error messages rather than silent garbage or crashes.

## Cases

Each case in `cases/` describes an adversarial input scenario:

| Case | Input Problem | Expected Behavior |
|------|--------------|-------------------|
| missing_pop_file | `--pop-a` points to nonexistent file | Generator exits with clear error |
| empty_vcf | VCF has header but zero variants | Preflight reports 0 SNPs, XP-CLR skipped |
| mismatched_ids | Population list IDs not in VCF | Preflight reports 0 matched samples |
| wrong_chr_names | Chromosome names in VCF don't match `--chr-len-file` | Generator or preflight warns about mismatch |
| single_sample_pop | One population has only 1 sample | XP-CLR should warn or fail, not silently run |
| no_snps_on_chr | Requested chromosome has zero SNPs | XP-CLR array task reports empty window |
| spaces_in_ids | Genotype IDs contain spaces | Generator handles or rejects with message |
| mixed_ploidy | VCF contains both diploid and haploid calls | Clear error or documented limitation |

## Status

Documented only. Automated test scripts will be built after Layer 1 and Layer 2 are stable.
