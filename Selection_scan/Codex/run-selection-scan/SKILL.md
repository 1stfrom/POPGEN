---
name: run-selection-scan
description: Build, submit, and monitor population-genetic selection scan workflows from BAM, FASTQ, or VCF inputs. Use when Codex needs to plan, generate Slurm scripts for, submit jobs for, QC, troubleshoot, or interpret ANGSD theta/pi/PCA runs, PLINK or vcftools summaries, Weir-Cockerham Fst windows, LD-informed XP-CLR scans, Slurm-array XP-CLR jobs, or checkpoint reports. Requires chromosome information and two comparison genotype-ID sets for selection scans. Submit jobs by default unless the user explicitly requests interactive mode.
---

# Run Selection Scan

## Overview

Use this skill to turn population-genetics inputs into an executable selection-scan workflow. Prefer the bundled script generator for reproducible command templates, checkpoint reporting, LD-informed XP-CLR window selection, and Slurm-array execution over chromosomes or genomic regions. Submit generated Slurm jobs by default unless the user explicitly requests interactive mode.

## Initial Checks

Collect or confirm these before generating commands:

- Input mode: aligned BAM list, paired FASTQs plus reference, or VCF/VCF.GZ.
- Reference FASTA path and whether `samtools faidx` and aligner indexes already exist.
- Required comparison groups: two genotype-ID list files, one for the object/target group and one for the reference/comparison group; use one genotype ID per line.
- Required chromosome information: explicit chromosome name/ID through `--chr`, a chromosome set through `--chromosomes` with `--chr-len-file`, or a region/chunk file with a chromosome column. Optional start/stop, window size, and step size can refine the scan region.
- LD information: empirical LD-decay distance in bp at the chosen r2 threshold when available, plus XP-CLR `--ld` pruning cutoff.
- Cluster details: module names, Slurm project directory, threads, memory, wall time, and array concurrency. Submission is the default; only switch to interactive/no-submit behavior when the user explicitly asks.

Ask only for missing values that change commands materially. Do not generate final pipeline scripts until chromosome information and both comparison genotype-ID sets are provided. If LD decay is missing, either keep an explicit user-provided window or generate a small window-size sensitivity plan rather than pretending the XP-CLR `--ld` cutoff alone defines physical window length. Do not ask whether to submit jobs; assume Slurm submission unless the user says interactive mode, no-submit, dry-run, or templates only.

## Required Checkpoints

Always report or generate scripts that report these checkpoints before interpretation:

- Comparison genotype-ID counts: number of requested genotype IDs in group A and group B, and how many are present in the VCF sample list when a VCF is used.
- SNP counts: total SNPs in the VCF, SNPs on the requested scan chromosome set or regions, and planned XP-CLR region count.
- Diversity values: theta/pi summaries from ANGSD `.pestPG` windows, including mean pairwise theta per site and mean Watterson theta per site when available.
- Scan parameters: LD decay value used for auto-windowing, XP-CLR `--ld`, window size, step size, min/max SNPs, chunk size, and array concurrency.

Preserve raw output files alongside checkpoint summaries.

## Workflow

1. Prepare BAMs only when starting from FASTQs.
   - Index the reference with `bwa index`.
   - Align paired reads with `bwa mem`, convert to BAM, sort, index, and optionally mark duplicates with Picard.
   - Keep a BAM list with one sorted/indexed BAM path per line.

2. Estimate diversity and PCA from BAMs with ANGSD when low or uneven depth makes genotype calls risky.
   - Use genotype likelihoods, mapping/base quality filters, `-doSaf`, and folded SFS when ancestral states are unavailable.
   - Run `realSFS`, `realSFS saf2theta`, then `thetaStat do_stat` for windowed theta/pi.
   - Use ANGSD IBS/covariance output for PCA when depth imbalance matters.

3. Use VCF-based summaries when reliable genotype calls are available.
   - Convert VCF to PLINK binary files for MAF, missingness, Hardy-Weinberg, heterozygosity, PCA, and pruning.
   - Use vcftools for windowed pi and Weir-Cockerham Fst between population sample lists.
   - Clamp negative windowed Fst to zero only as a reporting/post-processing choice and preserve the original file.

4. Choose XP-CLR windowing from LD and run XP-CLR as a Slurm array for heavy scans.
   - Prefer chromosome-array XP-CLR with `--chr-len-file` and `--chromosomes` so each Slurm array task scans one chromosome and loops through large outer windows, matching the HCC pattern used before.
   - Use `--xpclr-chunk-size` for the large outer scan window, commonly 7000000 bp, while keeping XP-CLR `--size 25000 --step 5000` for score windows unless project-specific LD/SNP-density checks justify changes.
   - Treat samplesA as the object/target population and samplesB as the reference population.
   - Merge windowed XP-CLR files with `05_merge_xpclr.sh` before plotting.

5. Submit, plot, report, and review outputs.
   - Submit generated Slurm jobs with `09_submit_jobs.sh` after reviewing paths, modules, resources, and array limits. If `sbatch` is unavailable, report that submission is blocked and give the exact helper command to run on the Slurm login node.
   - Inspect pi/theta, Fst, and XP-CLR score tracks by chromosome position.
   - Check sample-list consistency, chromosome naming, low-SNP windows, missingness, and population structure before interpreting peaks.
   - Include checkpoint summaries in the final report.

## Bundled Resources

- Read `references/pipeline_notes.md` when choosing commands, checkpoint metrics, LD/window defaults, Slurm arrays, or troubleshooting checks.
- Use `scripts/render_selection_scan_pipeline.py` to generate editable Slurm-friendly shell and R plotting templates:

```bash
python scripts/render_selection_scan_pipeline.py \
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

After reviewing paths, module names, sample lists, computed window/step values, Slurm resources, and array limits, submit by default with `bash selection_scan_run/scripts/09_submit_jobs.sh`. For BAM preparation or ANGSD jobs, set `SUBMIT_PREPARE_BAMS=1` and/or `SUBMIT_ANGSD=1` before running the helper. In interactive mode only, stop after generating scripts or run commands manually instead of submitting with `sbatch`.
