# Population-Genetic Selection Scan Notes

## Inputs

- BAM workflow: sorted, indexed BAM files; one path per line in a BAM list; reference FASTA; ANGSD and samtools available.
- VCF workflow: genotype-called VCF or VCF.GZ; two comparison genotype-ID files with one ID per line; PLINK/vcftools/bcftools available.
- XP-CLR workflow: VCF, samplesA object/target genotype-ID file, samplesB reference/comparison genotype-ID file, chromosome information through `--chr` or a region file, scan coordinates when needed, LD cutoff, and LD-decay distance when available.

## Required Checkpoints

Generate or request these checkpoints for every real scan:

- Chromosome information used for the scan: `--chr` or a region file with chromosome values.
- Group A genotype-ID count and group B genotype-ID count from the comparison list files.
- Number of group A and B genotype IDs present in the VCF sample list.
- Total SNP count in the VCF and SNP count on the required scan chromosome or regions.
- BAM count from the BAM list when ANGSD is used.
- Window size, step size, XP-CLR `--ld`, empirical LD-decay bp if used, min/max SNPs, chunk size, and Slurm array size/concurrency.
- Mean pairwise theta per site and Watterson theta per site from ANGSD `.pestPG` output after theta calculation.

Do not proceed to final script generation without chromosome information and two comparison genotype-ID sets. Use raw and post-processed outputs together in reports. Do not replace raw Fst, theta, or XP-CLR files with summarized files.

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

For heavy XP-CLR scans, generate a `xpclr_regions.tsv` file and submit an array job. Each row should contain `chr start stop`, using `NA` for start/stop only when scanning a whole chromosome in one task.

```bash
#SBATCH --array=1-40%8
REGION_LINE=$(awk -v task="$SLURM_ARRAY_TASK_ID" 'NF && $1 !~ /^#/ {i++; if (i == task) {print; exit}}' xpclr_regions.tsv)
read -r REGION_CHR REGION_START REGION_STOP <<< "$REGION_LINE"
```

Build XP-CLR command arguments from each array row, and write each task to a unique output prefix such as `prefix_xpclr_chr_start_stop`.

```bash
xpclr --out /full/path/prefix_xpclr_10_98000000_102999999 --input input.vcf --format vcf --samplesA pop_a.txt --samplesB pop_b.txt --chr 10 --start 98000000 --stop 102999999 --ld 0.7 --maxsnps 200 --minsnps 200 --size 25000 --step 5000
```

SamplesA is the object/target population. SamplesB is the reference population.

## QC and Interpretation

- Confirm sample IDs in population lists exactly match VCF/BAM sample names.
- Check chromosome names match between reference, VCF, and requested `--chr`.
- Use mapping quality and base quality filters for ANGSD; common teaching defaults are `-minMapQ 30` and `-minQ 20`.
- Review missingness and MAF before interpreting Fst or XP-CLR peaks.
- Report window size, step size, LD threshold, LD decay bp if used, min/max SNPs, population labels, array size, and whether SFS was folded.
- Preserve raw outputs alongside any post-processed files.
