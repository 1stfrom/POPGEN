---
name: run-selection-scan
description: Build LD-aware population-genetic selection scan pipelines from BAM, FASTQ, or VCF inputs. Use when planning, generating, QCing, troubleshooting, or interpreting ANGSD theta/pi/PCA runs, PLINK or vcftools summaries, Weir-Cockerham Fst windows, Slurm-array XP-CLR scans, or checkpoint reports. Requires chromosome information and two comparison genotype-ID sets for selection scans.
---

# Run Selection Scan

Use this skill to produce an executable population-genetics selection-scan workflow. Prefer the bundled generator for reproducible Slurm templates, checkpoint reports, LD-informed XP-CLR window selection, and Slurm-array XP-CLR execution.

## Inputs To Collect

Collect or infer these before generating commands:

- Input mode: aligned BAM list, paired FASTQs plus reference, or VCF/VCF.GZ.
- Reference FASTA path and whether `samtools faidx` and aligner indexes already exist.
- Required comparison groups: two genotype-ID list files for group A/object/target and group B/reference/comparison; use one genotype ID per line.
- Required chromosome information: explicit chromosome name/ID, or a region/chunk file with a chromosome column. Optional start/stop values can refine the scan region.
- Empirical LD-decay distance in bp at the chosen r2 threshold when available, plus XP-CLR `--ld` pruning cutoff.
- Slurm settings: workdir, modules, threads, memory, wall time, chunk size, and array concurrency.

Do not generate final pipeline scripts until chromosome information and both comparison genotype-ID sets are provided. If LD decay is missing, use an explicit user-provided window or propose a small window-size sensitivity plan. Do not treat XP-CLR `--ld` as a physical distance.

## Required Checkpoints

Always report or generate scripts that report:

- Group A and group B genotype-ID counts from the comparison list files.
- Number of group A and group B genotype IDs present in the VCF sample list when a VCF is used.
- Total VCF SNP/variant count, scan-chromosome count, and planned XP-CLR region count.
- Mean pairwise theta per site and mean Watterson theta per site from ANGSD `.pestPG` windows when available.
- LD decay value used for auto-windowing, XP-CLR `--ld`, window size, step size, min/max SNPs, chunk size, and Slurm array concurrency.

Preserve raw outputs alongside checkpoint summaries.

## Workflow

1. Prepare BAMs only when starting from FASTQs: index the reference, align with `bwa mem`, sort/index BAMs, and keep one BAM path per line in a BAM list.
2. Use ANGSD for theta/pi/PCA when low or uneven depth makes hard genotype calls risky.
3. Use PLINK and vcftools for VCF-based MAF, missingness, HWE, heterozygosity, PCA, pi, and Weir-Cockerham Fst when genotype calls are reliable.
4. Choose XP-CLR windows from empirical LD decay when possible. Use chunks/regions for Slurm arrays and overlap chunks by at least one XP-CLR window unless curated regions are provided.
5. Plot and review theta/pi, Fst, and XP-CLR scores. Check sample-list consistency, chromosome naming, missingness, low-SNP windows, and population structure before interpreting peaks.

## Bundled Generator

Use the generator from the skill directory so the path works in project, personal, or plugin installs:

```bash
python3 ${CLAUDE_SKILL_DIR}/scripts/render_selection_scan_pipeline.py \
  --outdir selection_scan_run \
  --prefix maize \
  --reference maize-genome-V5.fa \
  --bam-list bam_list_maize.txt \
  --vcf TEO_LR_MZ_test.vcf.gz \
  --pop-a maize.txt \
  --pop-b teo.txt \
  --chr 10 \
  --start 98000000 \
  --stop 105000000 \
  --auto-window \
  --ld-decay-bp 5000 \
  --xpclr-chunk-size 5000000 \
  --array-concurrency 8
```

Read `references/pipeline_notes.md` for command patterns, LD-window defaults, checkpoint definitions, and troubleshooting details when needed. Run generated scripts only after reviewing paths, module names, sample lists, computed window/step values, Slurm resources, and array limits.

If the user invokes `/run-selection-scan $ARGUMENTS`, treat `$ARGUMENTS` as their dataset-specific requirements and convert them into generator flags or a short list of missing parameters.
