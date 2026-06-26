# Population-Genetic Selection Scan Notes

## Inputs

- BAM workflow: sorted, indexed BAM files; one path per line in a BAM list; reference FASTA; ANGSD and samtools available.
- VCF workflow: genotype-called VCF or VCF.GZ; two comparison genotype-ID files with one ID per line; PLINK/vcftools/bcftools available.
- XP-CLR workflow: VCF, samplesA object/target genotype-ID file, samplesB reference/comparison genotype-ID file, chromosome information through `--chr`, `--chromosomes`, a region file, or a chromosome-length table, scan coordinates when needed, LD cutoff, and LD-decay distance when available.

## Required Checkpoints

Generate or request these checkpoints for every real scan:

- Chromosome information used for the scan: `--chr`, `--chromosomes` plus `--chr-len-file`, or a region file with chromosome values.
- Group A genotype-ID count and group B genotype-ID count from the comparison list files.
- Number of group A and B genotype IDs present in the VCF sample list.
- Total SNP count in the VCF and SNP count on the requested scan chromosome set or regions.
- BAM count from the BAM list when ANGSD is used.
- Window size, step size, XP-CLR `--ld`, empirical LD-decay bp if used, min/max SNPs, chunk size, and Slurm array size/concurrency.
- Mean pairwise theta per site and Watterson theta per site from ANGSD `.pestPG` output after theta calculation.

Do not proceed to final script generation without chromosome information and two comparison genotype-ID sets. Use raw and post-processed outputs together in reports. Do not replace raw Fst, theta, or XP-CLR files with summarized files.

## Default Slurm Submission Policy

Submit selection-scan jobs by default after generating scripts and reviewing paths, modules, resources, and Slurm array limits. Do not ask whether to submit unless the user has already requested interactive mode, no-submit mode, dry-run behavior, or templates only.

Use the generated submit helper:

```bash
bash selection_scan_run/scripts/09_submit_jobs.sh
```

The helper submits the default VCF/XP-CLR workflow in dependency order: preflight checkpoints, VCF statistics/Fst, XP-CLR array, XP-CLR merge, plotting, and checkpoint report. Submit BAM preparation and ANGSD jobs only when those inputs are part of the request:

```bash
SUBMIT_PREPARE_BAMS=1 SUBMIT_ANGSD=1 bash selection_scan_run/scripts/09_submit_jobs.sh
```

If `sbatch` is unavailable in the current shell, report that submission is blocked and provide the exact helper command to run on the Slurm login node. In explicit interactive mode, run scripts manually or provide commands without submitting jobs.

## LD-Informed XP-CLR Windows

XP-CLR `--ld` is an LD pruning/correlation cutoff. It is not itself a physical distance. For physical window choice, prefer an empirical LD-decay distance such as the bp distance where mean r2 drops below the selected threshold.

Recommended rule when the user provides LD decay:

- Set XP-CLR window size to `round_up(max(25000, ld_decay_bp * 5), 1000)` unless the species/project has a validated convention.
- Set step size to about 20 percent of the window, rounded to 1000 bp, unless the user requests a denser scan.
- Use array chunk overlap at least one XP-CLR window so edge windows can be reviewed or dropped later.
- If SNP density is low, increase the window or lower `--minsnps` only after reporting the affected SNP counts.

If only the XP-CLR `--ld` cutoff is known, keep an explicit default window such as 25 kb or generate a sensitivity sweep rather than claiming the cutoff determines the physical window.

## Command Patterns

### BAM Preparation

```bash
bwa index reference.fa
bwa mem -t 16 reference.fa sample_R1.fastq.gz sample_R2.fastq.gz > sample.sam
samtools view -bS sample.sam > sample.bam
samtools sort sample.bam -o sample.sorted.bam
samtools index sample.sorted.bam
picard -Xmx60g MarkDuplicates I=sample.sorted.bam O=sample.sorted.picard.bam M=sample.sorted.picard.metrics AS=true
```

### ANGSD Diversity and Theta

Use folded SFS when ancestral states are unavailable; then Tajima's D, Watterson theta, and pairwise theta are meaningful.

```bash
samtools faidx reference.fa
angsd -bam bam_list.txt -doMaf 1 -doMajorMinor 1 -uniqueOnly 1 -minMapQ 30 -minQ 20 -minInd 6 -doSaf 1 -anc reference.fa -GL 2 -out prefix -P 4
realSFS prefix.saf.idx -fold 1 -P 4 > prefix.sfs
realSFS saf2theta prefix.saf.idx -outname prefix -sfs prefix.sfs -fold 1 -P 4
thetaStat do_stat prefix.thetas.idx -win 25000 -step 5000 -outnames prefix.thetasWindow25kb
```

The `.pestPG` file contains summed per-site estimates by region. Divide theta columns by `nSites` for per-site estimates.

### ANGSD PCA

```bash
angsd -bam bam_list.txt -minMapQ 30 -minQ 20 -GL 2 -doMajorMinor 1 -doMaf 1 -SNP_pval 2e-6 -doIBS 1 -doCounts 1 -doCov 1 -makeMatrix 1 -minMaf 0.05 -out prefix -P 4
```

Use eigen decomposition of `prefix.covMat` to plot PC1/PC2.

### PLINK and vcftools

```bash
plink --vcf input.vcf --make-bed --out prefix
plink --bfile prefix --freq --missing --hardy --het --out prefix
plink --bfile prefix --pca 10 --out prefix
plink --bfile prefix --indep-pairwise 100 10 0.1 --out prefix_prune
plink --bfile prefix --extract prefix_prune.prune.in --make-bed --out prefix_pruned
vcftools --vcf input.vcf --window-pi 25000 --window-pi-step 5000 --out prefix
vcftools --vcf input.vcf --weir-fst-pop pop_a.txt --weir-fst-pop pop_b.txt --fst-window-size 25000 --fst-window-step 5000 --out popA_vs_popB
awk 'NR == 1 {print; next} {if ($5 < 0) $5 = 0; print}' popA_vs_popB.windowed.weir.fst > popA_vs_popB.windowed_fixed.fst
```

Use `--gzvcf` instead of `--vcf` with vcftools when the input is `.vcf.gz`.

### XP-CLR Slurm Array

For heavy XP-CLR scans, prefer the chromosome-length array pattern used on HCC: one Slurm array task per chromosome, chromosome lengths from a two-column table, and a loop over large outer windows inside each task. Use 7000000 bp as the default outer scan window from the prior workflow, unless LD/SNP-density checks justify a different value. XP-CLR scoring windows can remain `--size 25000 --step 5000`.

```bash
#SBATCH --array=1-10
CHR_LEN_FILE=../../data/chr_length_V5.txt
VCF=../../data/SNP/hmp321_282_agpv5_maf005_miss03.vcf
SAMPLES_A=../../data/filtered_temporal.txt
SAMPLES_B=../../data/filtered_tropical.txt
OUT_DIR=../../cache
WIN_SIZE=7000000
CHR=$SLURM_ARRAY_TASK_ID
CHR_LEN=$(awk -v c=$CHR '$1 == c {print $2; exit}' "$CHR_LEN_FILE")
NUM_WIN=$(( (CHR_LEN + WIN_SIZE - 1) / WIN_SIZE ))
```

For each chromosome window, write a unique output file and run XP-CLR with the two genotype-ID files:

```bash
OUT_FILE=${OUT_DIR}/Chr${CHR}_start${START}_stop${STOP}.xpclr
xpclr --out "$OUT_FILE" --input "$VCF" --format vcf --samplesA "$SAMPLES_A" --samplesB "$SAMPLES_B" --chr "$CHR" --ld 0.7 --start "$START" --stop "$STOP" --maxsnps 200 --minsnps 200 --size 25000 --step 5000
```

SamplesA is the object/target population. SamplesB is the reference population. For lighter targeted scans, a region-file array remains acceptable.

### Merge XP-CLR Windows Before Plotting

When XP-CLR is run by many chromosome windows, merge the output files before visualization:

```bash
head -n 1 $(ls Chr*_*.xpclr | sort -V | head -1) > ../merged_xpclr.txt
for f in $(ls Chr*_*.xpclr | sort -V); do
  tail -n +2 "$f"
done >> ../merged_xpclr.txt
```

The bundled generator writes `05_merge_xpclr.sh` for this step and `09_submit_jobs.sh` to submit the dependency-ordered Slurm workflow.

### Fst Scan Template

The Fst scan should stay close to this vcftools pattern:

```bash
vcftools --vcf input.vcf --weir-fst-pop group_a.txt --weir-fst-pop group_b.txt --fst-window-size 25000 --fst-window-step 5000 --out groupA_vs_groupB
```

### Visualization Templates

For Fst, use `WEIGHTED_FST` by default, compute midpoint positions from `BIN_START` and `BIN_END`, use cumulative chromosome offsets, and draw a 99th percentile threshold line. For XP-CLR, read the merged XP-CLR file, compute `mid = (start + stop) / 2`, join chromosome lengths, compute genome-wide positions, and draw a 99th percentile XP-CLR threshold line.

## QC and Interpretation

- Confirm sample IDs in population lists exactly match VCF/BAM sample names.
- Check chromosome names match between reference, VCF, and requested `--chr`.
- Use mapping quality and base quality filters for ANGSD; common teaching defaults are `-minMapQ 30` and `-minQ 20`.
- Review missingness and MAF before interpreting Fst or XP-CLR peaks.
- Report outer XP-CLR chromosome-window size, XP-CLR score window size/step, LD threshold, LD decay bp if used, min/max SNPs, comparison labels, chromosome array size, and whether SFS was folded.
- Preserve raw outputs alongside any post-processed files.
