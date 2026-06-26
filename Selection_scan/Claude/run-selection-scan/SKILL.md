---
name: run-selection-scan
description: Build, submit, and monitor LD-aware population-genetic selection scan pipelines from BAM, FASTQ, or VCF inputs. Use when planning, generating Slurm scripts, submitting jobs, QCing, troubleshooting, or interpreting ANGSD theta/pi/PCA runs, PLINK or vcftools summaries, Weir-Cockerham Fst windows, Slurm-array XP-CLR scans, or checkpoint reports. Requires chromosome information and two comparison genotype-ID sets for selection scans. Submit jobs by default unless the user explicitly requests interactive mode.
---

# Run Selection Scan

Use this skill to produce an executable population-genetics selection-scan workflow. Prefer the bundled generator for reproducible Slurm templates, checkpoint reports, LD-informed XP-CLR window selection, and Slurm-array XP-CLR execution over chromosomes or genomic regions. Submit generated Slurm jobs by default unless the user explicitly requests interactive mode.

## Inputs To Collect

Collect or infer these before generating commands:

- Input mode: aligned BAM list, paired FASTQs plus reference, or VCF/VCF.GZ.
- Reference FASTA path and whether `samtools faidx` and aligner indexes already exist.
- Required comparison groups: two genotype-ID list files for group A/object/target and group B/reference/comparison; use one genotype ID per line.
- Required chromosome information: explicit chromosome name/ID, a chromosome set through `--chromosomes` with `--chr-len-file`, or a region/chunk file with a chromosome column. Optional start/stop values can refine the scan region.
- Empirical LD-decay distance in bp at the chosen r2 threshold when available, plus XP-CLR `--ld` pruning cutoff.
- Slurm settings: workdir, modules, threads, memory, wall time, chunk size, and array concurrency. Submission is the default; only switch to interactive/no-submit behavior when the user explicitly asks.

Do not generate final pipeline scripts until chromosome information and both comparison genotype-ID sets are provided. If LD decay is missing, use an explicit user-provided window or propose a small window-size sensitivity plan. Do not treat XP-CLR `--ld` as a physical distance. Do not ask whether to submit jobs; assume Slurm submission unless the user says interactive mode, no-submit, dry-run, or templates only.

## Required Checkpoints

Always report or generate scripts that report:

- Group A and group B genotype-ID counts from the comparison list files.
- Number of group A and group B genotype IDs present in the VCF sample list when a VCF is used.
- Total VCF SNP/variant count, requested scan-chromosome-set count, and planned XP-CLR region count.
- Mean pairwise theta per site and mean Watterson theta per site from ANGSD `.pestPG` windows when available.
- LD decay value used for auto-windowing, XP-CLR `--ld`, window size, step size, min/max SNPs, chunk size, and Slurm array concurrency.

Preserve raw outputs alongside checkpoint summaries.

## Workflow

1. Prepare BAMs only when starting from FASTQs: index the reference, align with `bwa mem`, sort/index BAMs, and keep one BAM path per line in a BAM list.
2. Use ANGSD for theta/pi/PCA when low or uneven depth makes hard genotype calls risky.
3. Use PLINK and vcftools for VCF-based MAF, missingness, HWE, heterozygosity, PCA, pi, and Weir-Cockerham Fst when genotype calls are reliable.
4. For heavy XP-CLR scans, prefer chromosome-array execution with `--chr-len-file` and `--chromosomes`: each Slurm array task scans one chromosome and loops over large outer windows, commonly 7000000 bp, while XP-CLR score windows remain `--size 25000 --step 5000` unless LD/SNP-density checks justify changes.
5. Merge windowed XP-CLR files with `05_merge_xpclr.sh` before plotting, then submit the generated Slurm jobs with `09_submit_jobs.sh` by default. Review theta/pi, Fst, and XP-CLR scores after jobs finish. Check sample-list consistency, chromosome naming, missingness, low-SNP windows, and population structure before interpreting peaks.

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
  --chr-len-file ../../data/chr_length_V5.txt \
  --chromosomes 1-10 \
  --auto-window \
  --ld-decay-bp 5000 \
  --xpclr-chunk-size 7000000 \
  --mail-user nathanchu@huskers.unl.edu
```

Read `references/pipeline_notes.md` for command patterns, LD-window defaults, checkpoint definitions, and troubleshooting details when needed. After reviewing paths, module names, sample lists, computed window/step values, Slurm resources, and array limits, submit by default with `bash selection_scan_run/scripts/09_submit_jobs.sh`. For BAM preparation or ANGSD jobs, set `SUBMIT_PREPARE_BAMS=1` and/or `SUBMIT_ANGSD=1` before running the helper. In interactive mode only, stop after generating scripts or run commands manually instead of submitting with `sbatch`.

If the user invokes `/run-selection-scan $ARGUMENTS`, treat `$ARGUMENTS` as their dataset-specific requirements and convert them into generator flags or a short list of missing parameters.
