#!/usr/bin/env python3
"""Render editable selection-scan pipeline templates."""

from __future__ import annotations

import argparse
import math
import shutil
import stat
from pathlib import Path
from textwrap import dedent


def positive_int(value: str) -> int:
    parsed = int(value)
    if parsed <= 0:
        raise argparse.ArgumentTypeError("must be > 0")
    return parsed


def nonnegative_int(value: str) -> int:
    parsed = int(value)
    if parsed < 0:
        raise argparse.ArgumentTypeError("must be >= 0")
    return parsed


def vcftools_flag(vcf: str) -> str:
    return "--gzvcf" if vcf.endswith(".vcf.gz") else "--vcf"


def round_up(value: int | float, quantum: int) -> int:
    return int(math.ceil(float(value) / quantum) * quantum)


def resolve_windowing(args: argparse.Namespace) -> None:
    if args.auto_window:
        if args.ld_decay_bp is None:
            raise SystemExit("--auto-window requires --ld-decay-bp")
        args.window = round_up(max(args.min_window, args.ld_decay_bp * args.ld_window_factor), args.round_window_to)
        if args.step is None:
            args.step = round_up(max(args.min_step, args.window * args.step_fraction), args.round_window_to)
        args.window_note = (
            f"auto from LD decay {args.ld_decay_bp} bp: "
            f"window=max({args.min_window}, decay*{args.ld_window_factor}), step={args.step}"
        )
    else:
        args.window = args.window or 25000
        args.step = args.step or 5000
        args.window_note = "manual/default windowing"

    if args.xpclr_chunk_overlap is None:
        args.xpclr_chunk_overlap = args.window
    if args.xpclr_chunk_size and args.xpclr_chunk_overlap >= args.xpclr_chunk_size:
        raise SystemExit("--xpclr-chunk-overlap must be smaller than --xpclr-chunk-size")


def write_executable(path: Path, content: str) -> None:
    path.write_text(content, encoding="utf-8")
    path.chmod(path.stat().st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)



def parse_chromosomes(value: str | None) -> list[str]:
    if not value:
        return []
    chroms: list[str] = []
    for item in value.replace(",", " ").split():
        if "-" in item:
            left, right = item.split("-", 1)
            if left.isdigit() and right.isdigit():
                step = 1 if int(left) <= int(right) else -1
                chroms.extend(str(i) for i in range(int(left), int(right) + step, step))
            else:
                chroms.append(item)
        else:
            chroms.append(item)
    return chroms


def chromosome_candidates_from_regions(path: str | None) -> list[str]:
    if not path:
        return []
    source = Path(path)
    if not source.exists():
        return []
    chroms: list[str] = []
    seen: set[str] = set()
    for line in source.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        chrom = stripped.split()[0]
        if chrom.lower() in {"chr", "chrom", "chromosome"}:
            continue
        if chrom not in seen:
            seen.add(chrom)
            chroms.append(chrom)
    return chroms


def chromosome_candidates_from_length_file(path: str | None) -> list[str]:
    if not path:
        return []
    source = Path(path)
    if not source.exists():
        return []
    chroms: list[str] = []
    seen: set[str] = set()
    for line in source.read_text(encoding="utf-8").splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        chrom = stripped.split()[0]
        if chrom.lower() in {"chr", "chrom", "chromosome"}:
            continue
        if chrom not in seen:
            seen.add(chrom)
            chroms.append(chrom)
    return chroms


def resolve_chromosomes(args: argparse.Namespace) -> list[str]:
    chroms = parse_chromosomes(args.chromosomes)
    if chroms:
        return chroms
    if args.chrom:
        return [args.chrom]
    chroms = chromosome_candidates_from_regions(args.regions_file)
    if chroms:
        return chroms
    return chromosome_candidates_from_length_file(args.chr_len_file)

def normalize_region_fields(parts: list[str]) -> tuple[str, str, str]:
    chrom = parts[0]
    start = parts[1] if len(parts) > 1 else "NA"
    stop = parts[2] if len(parts) > 2 else "NA"
    return chrom, start, stop



def build_regions(args: argparse.Namespace, outdir: Path) -> tuple[Path, int]:
    region_path = outdir / "xpclr_regions.tsv"
    regions: list[tuple[str, str, str]] = []

    if args.regions_file:
        source = Path(args.regions_file)
        if not source.exists():
            raise SystemExit(f"regions file not found: {source}")
        for line in source.read_text(encoding="utf-8").splitlines():
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            parts = stripped.split()
            if parts[0].lower() in {"chr", "chrom", "chromosome"}:
                continue
            regions.append(normalize_region_fields(parts))
    elif args.start and args.stop:
        if not args.chrom:
            raise SystemExit("--start/--stop region generation requires --chr")
        start = int(args.start)
        stop = int(args.stop)
        if stop < start:
            raise SystemExit("--stop must be >= --start")
        if args.xpclr_chunk_size:
            current = start
            while current <= stop:
                chunk_stop = min(stop, current + args.xpclr_chunk_size - 1)
                regions.append((args.chrom, str(current), str(chunk_stop)))
                if chunk_stop == stop:
                    break
                current = chunk_stop - args.xpclr_chunk_overlap + 1
        else:
            regions.append((args.chrom, str(start), str(stop)))
    else:
        for chrom in args.xpclr_chromosomes:
            regions.append((chrom, "NA", "NA"))

    if not regions:
        raise SystemExit("no XP-CLR regions were generated")

    region_path.write_text("".join(f"{chrom}\t{start}\t{stop}\n" for chrom, start, stop in regions), encoding="utf-8")
    return region_path, len(regions)


def build_chromosome_file(args: argparse.Namespace, outdir: Path) -> tuple[Path, int]:
    chrom_path = outdir / "xpclr_chromosomes.txt"
    chroms = args.xpclr_chromosomes
    if not chroms:
        raise SystemExit("no XP-CLR chromosomes were resolved")
    chrom_path.write_text("".join(f"{chrom}\n" for chrom in chroms), encoding="utf-8")
    return chrom_path, len(chroms)



def slurm_header(args: argparse.Namespace, job_name: str, array_count: int | None = None) -> str:
    lines = [
        "#!/bin/bash -l",
        f"#SBATCH -D {args.workdir}",
        f"#SBATCH -o {args.logdir}/{job_name}-%j.out",
        f"#SBATCH -e {args.logdir}/{job_name}-%j.err",
        f"#SBATCH -J {job_name}",
        f"#SBATCH -t {args.time}",
        f"#SBATCH --ntasks={args.threads}",
        f"#SBATCH --cpus-per-task={args.cpus_per_task}",
        f"#SBATCH --mem={args.mem}",
    ]
    if array_count is not None:
        array_spec = f"1-{array_count}"
        if args.array_concurrency:
            array_spec += f"%{args.array_concurrency}"
        lines.append(f"#SBATCH --array={array_spec}")
    if args.mail_user:
        lines.append(f"#SBATCH --mail-user={args.mail_user}")
        lines.append(f"#SBATCH --mail-type={args.mail_type}")
    lines.extend(["", "set -euo pipefail", f"mkdir -p {args.logdir}", ""])
    return "\n".join(lines) + "\n"


def render_preflight(args: argparse.Namespace) -> str:
    return slurm_header(args, f"{args.prefix}_preflight") + dedent(
        f"""\
        module load {args.modules_report}

        VCF="{args.vcf}"
        BAM_LIST="{args.bam_list}"
        POP_A="{args.pop_a}"
        POP_B="{args.pop_b}"
        REGIONS_FILE="{args.xpclr_regions_file}"
        CHROM_FILE="{args.xpclr_chromosomes_file}"
        PREFIX="{args.prefix}"
        SCAN_CHR="{args.chrom or 'from_regions_file'}"
        SUMMARY="${{PREFIX}}.preflight_checkpoints.tsv"

        report() {{ printf "%s\\t%s\\n" "$1" "$2" | tee -a "$SUMMARY"; }}
        count_list() {{ awk 'NF && $1 !~ /^#/ {{n++}} END {{print n+0}}' "$1"; }}

        printf "metric\\tvalue\\n" > "$SUMMARY"
        report "pop_a_sample_list" "$POP_A"
        report "pop_b_sample_list" "$POP_B"
        report "pop_a_requested_samples" "$(count_list "$POP_A")"
        report "pop_b_requested_samples" "$(count_list "$POP_B")"
        report "bam_list" "$BAM_LIST"
        if [[ -s "$BAM_LIST" ]]; then report "bam_count" "$(count_list "$BAM_LIST")"; else report "bam_count" "0"; fi
        report "xpclr_regions" "$REGIONS_FILE"
        report "xpclr_region_count" "$(count_list "$REGIONS_FILE")"
        report "xpclr_chromosomes" "$CHROM_FILE"
        report "xpclr_chromosome_count" "$(count_list "$CHROM_FILE")"
        report "xpclr_ld_cutoff" "{args.ld}"
        report "ld_decay_bp_used" "{args.ld_decay_bp if args.ld_decay_bp is not None else 'NA'}"
        report "window_selection" "{args.window_note}"
        report "xpclr_window_bp" "{args.window}"
        report "xpclr_step_bp" "{args.step}"
        report "xpclr_min_snps" "{args.min_snps}"
        report "xpclr_max_snps" "{args.max_snps}"
        report "xpclr_chunk_size" "{args.xpclr_chunk_size if args.xpclr_chunk_size else 'NA'}"
        report "xpclr_chunk_overlap" "{args.xpclr_chunk_overlap}"
        report "slurm_array_concurrency" "{args.array_concurrency}"

        if [[ -s "$VCF" ]]; then
          bcftools query -l "$VCF" > "${{PREFIX}}.vcf.samples.txt"
          report "vcf_samples" "$(awk 'NF {{n++}} END {{print n+0}}' "${{PREFIX}}.vcf.samples.txt")"
          report "pop_a_samples_in_vcf" "$(comm -12 <(awk 'NF && $1 !~ /^#/ {{print $1}}' "$POP_A" | sort -u) <(sort -u "${{PREFIX}}.vcf.samples.txt") | wc -l | awk '{{print $1}}')"
          report "pop_b_samples_in_vcf" "$(comm -12 <(awk 'NF && $1 !~ /^#/ {{print $1}}' "$POP_B" | sort -u) <(sort -u "${{PREFIX}}.vcf.samples.txt") | wc -l | awk '{{print $1}}')"
          report "vcf_total_variant_records" "$(bcftools view -H "$VCF" | awk 'END {{print NR+0}}')"
          report "vcf_total_snp_records" "$(bcftools view -H -v snps "$VCF" | awk 'END {{print NR+0}}')"
          if [[ -s "$CHROM_FILE" ]]; then
            report "vcf_snp_records_on_scan_chromosomes" "$(awk 'NR == FNR {{chrom[$1]=1; next}} ($1 in chrom) {{n++}} END {{print n+0}}' "$CHROM_FILE" <(bcftools view -H -v snps "$VCF"))"
          elif [[ "$SCAN_CHR" != "from_regions_file" ]]; then
            report "vcf_snp_records_on_scan_chromosomes" "$(bcftools view -H -v snps "$VCF" | awk -v chr="$SCAN_CHR" '$1 == chr {{n++}} END {{print n+0}}')"
          else
            report "vcf_snp_records_on_scan_chromosomes" "not_counted_regions_file"
          fi
        else
          report "vcf_status" "missing_or_empty:$VCF"
        fi
        """
    )


def render_prepare_bams(args: argparse.Namespace) -> str:
    return slurm_header(args, f"{args.prefix}_prep_bams") + dedent(
        f"""\
        module load {args.modules_align}

        # samples.tsv columns: sample_id<TAB>read1.fastq.gz<TAB>read2.fastq.gz
        SAMPLES_TSV="{args.samples_tsv}"
        REFERENCE="{args.reference}"
        OUTDIR="{args.bam_outdir}"

        mkdir -p "$OUTDIR"
        bwa index "$REFERENCE"

        while IFS=$'\t' read -r sample read1 read2; do
          [[ -z "${{sample:-}}" || "$sample" == sample* ]] && continue
          bwa mem -t {args.threads} "$REFERENCE" "$read1" "$read2" \\
            | samtools view -bSh - \\
            | samtools sort -o "$OUTDIR/${{sample}}.sorted.bam" -
          samtools index "$OUTDIR/${{sample}}.sorted.bam"
        done < "$SAMPLES_TSV"

        find "$OUTDIR" -name '*.sorted.bam' | sort > "{args.bam_list}"
        """
    )


def render_angsd(args: argparse.Namespace) -> str:
    return slurm_header(args, f"{args.prefix}_angsd") + dedent(
        f"""\
        module load {args.modules_angsd}

        REFERENCE="{args.reference}"
        BAM_LIST="{args.bam_list}"
        PREFIX="{args.prefix}"

        samtools faidx "$REFERENCE"

        angsd -bam "$BAM_LIST" \\
          -doMaf 1 -doMajorMinor 1 -uniqueOnly 1 \\
          -minMapQ {args.min_mapq} -minQ {args.min_q} -minInd {args.min_ind} \\
          -doSaf 1 -anc "$REFERENCE" -GL {args.gl_model} \\
          -out "$PREFIX" -P {args.threads}

        realSFS "$PREFIX.saf.idx" -fold 1 -P {args.threads} > "$PREFIX.sfs"
        realSFS saf2theta "$PREFIX.saf.idx" -outname "$PREFIX" -sfs "$PREFIX.sfs" -fold 1 -P {args.threads}
        thetaStat do_stat "$PREFIX.thetas.idx" -win {args.window} -step {args.step} -outnames "$PREFIX.thetasWindow{args.window}"

        angsd -bam "$BAM_LIST" \\
          -minMapQ {args.min_mapq} -minQ {args.min_q} -GL {args.gl_model} \\
          -doMajorMinor 1 -doMaf 1 -SNP_pval {args.snp_pval} \\
          -doIBS 1 -doCounts 1 -doCov 1 -makeMatrix 1 \\
          -minMaf {args.min_maf} -out "$PREFIX" -P {args.threads}
        """
    )


def render_vcf_stats(args: argparse.Namespace) -> str:
    fst_prefix = f"{args.prefix}_{Path(args.pop_a).stem}_vs_{Path(args.pop_b).stem}"
    flag = vcftools_flag(args.vcf)
    return slurm_header(args, f"{args.prefix}_vcf_stats") + dedent(
        f"""\
        module load {args.modules_vcf}

        VCF="{args.vcf}"
        PREFIX="{args.prefix}"
        POP_A="{args.pop_a}"
        POP_B="{args.pop_b}"
        FST_PREFIX="{fst_prefix}"

        plink --vcf "$VCF" --make-bed --out "$PREFIX"
        plink --bfile "$PREFIX" --freq --missing --hardy --het --out "$PREFIX"
        plink --bfile "$PREFIX" --pca 10 --out "$PREFIX"
        plink --bfile "$PREFIX" --indep-pairwise 100 10 0.1 --out "${{PREFIX}}_prune"
        plink --bfile "$PREFIX" --extract "${{PREFIX}}_prune.prune.in" --make-bed --out "${{PREFIX}}_pruned"

        vcftools {flag} "$VCF" --window-pi {args.window} --window-pi-step {args.step} --out "$PREFIX"
        vcftools {flag} "$VCF" --weir-fst-pop "$POP_A" --weir-fst-pop "$POP_B" \\
          --fst-window-size {args.window} --fst-window-step {args.step} --out "$FST_PREFIX"

        awk 'NR == 1 {{print; next}} {{if ($5 < 0) $5 = 0; print}}' \\
          "$FST_PREFIX.windowed.weir.fst" > "$FST_PREFIX.windowed_fixed.fst"
        """
    )



def render_xpclr_array(args: argparse.Namespace) -> str:
    xpclr_out_base = Path(args.xpclr_out or Path(args.outdir).resolve() / "xpclr_out" / f"{args.prefix}_xpclr")
    if args.chr_len_file:
        return slurm_header(args, f"{args.prefix}_xpclr", array_count=args.xpclr_chromosome_count) + dedent(
            f"""\
            module load {args.modules_xpclr}

            CHR_LEN_FILE="{args.chr_len_file}"
            VCF="{args.vcf}"
            SAMPLES_A="{args.pop_a}"
            SAMPLES_B="{args.pop_b}"
            OUT_DIR="{xpclr_out_base.parent}"
            CHROM_FILE="{args.xpclr_chromosomes_file}"

            WIN_SIZE={args.xpclr_chunk_size}
            XPCLR_SIZE={args.window}
            XPCLR_STEP={args.step}
            CHR=$(awk -v task="$SLURM_ARRAY_TASK_ID" 'NF && $1 !~ /^#/ {{i++; if (i == task) {{print $1; exit}}}}' "$CHROM_FILE")
            if [[ -z "${{CHR:-}}" ]]; then
              echo "No chromosome found for SLURM_ARRAY_TASK_ID=$SLURM_ARRAY_TASK_ID" >&2
              exit 1
            fi

            mkdir -p "$OUT_DIR"
            CHR_LEN=$(awk -v c="$CHR" '$1 == c {{print $2; exit}}' "$CHR_LEN_FILE")
            if [[ -z "${{CHR_LEN:-}}" ]]; then
              echo "Could not find chromosome length for chr=$CHR in $CHR_LEN_FILE" >&2
              exit 1
            fi

            NUM_WIN=$(( (CHR_LEN + WIN_SIZE - 1) / WIN_SIZE ))
            echo "Chr $CHR: length=$CHR_LEN bp -> $NUM_WIN windows of size $WIN_SIZE"

            for (( i=0; i<NUM_WIN; i++ )); do
              START=$(( i * WIN_SIZE + 1 ))
              STOP=$(( START + WIN_SIZE - 1 ))
              if (( STOP > CHR_LEN )); then
                STOP=$CHR_LEN
              fi

              OUT_FILE="${{OUT_DIR}}/Chr${{CHR}}_start${{START}}_stop${{STOP}}.xpclr"
              echo "  [$((i+1))/$NUM_WIN] start=$START stop=$STOP -> $OUT_FILE"
              xpclr \\
                --out "$OUT_FILE" \\
                --input "$VCF" --format vcf \\
                --samplesA "$SAMPLES_A" --samplesB "$SAMPLES_B" \\
                --chr "$CHR" --ld {args.ld} \\
                --start "$START" --stop "$STOP" \\
                --maxsnps {args.max_snps} --minsnps {args.min_snps} \\
                --size "$XPCLR_SIZE" --step "$XPCLR_STEP"
            done
            """
        )

    return slurm_header(args, f"{args.prefix}_xpclr", array_count=args.xpclr_region_count) + dedent(
        f"""\
        module load {args.modules_xpclr}

        VCF="{args.vcf}"
        POP_A="{args.pop_a}"
        POP_B="{args.pop_b}"
        REGIONS_FILE="{args.xpclr_regions_file}"
        XPCLR_OUT_BASE="{xpclr_out_base}"

        mkdir -p "$(dirname "$XPCLR_OUT_BASE")"

        REGION_LINE=$(awk -v task="$SLURM_ARRAY_TASK_ID" 'NF && $1 !~ /^#/ {{i++; if (i == task) {{print; exit}}}}' "$REGIONS_FILE")
        if [[ -z "$REGION_LINE" ]]; then
          echo "No region found for SLURM_ARRAY_TASK_ID=$SLURM_ARRAY_TASK_ID" >&2
          exit 1
        fi
        read -r REGION_CHR REGION_START REGION_STOP <<< "$REGION_LINE"

        REGION_ARGS=(--chr "$REGION_CHR")
        REGION_LABEL="$REGION_CHR"
        if [[ "${{REGION_START:-NA}}" != "NA" && "${{REGION_STOP:-NA}}" != "NA" ]]; then
          REGION_ARGS+=(--start "$REGION_START" --stop "$REGION_STOP")
          REGION_LABEL="${{REGION_CHR}}_${{REGION_START}}_${{REGION_STOP}}"
        fi

        xpclr \\
          --out "${{XPCLR_OUT_BASE}}_${{REGION_LABEL}}" \\
          --input "$VCF" \\
          --format vcf \\
          --samplesA "$POP_A" \\
          --samplesB "$POP_B" \\
          "${{REGION_ARGS[@]}}" \\
          --ld {args.ld} \\
          --maxsnps {args.max_snps} \\
          --minsnps {args.min_snps} \\
          --size {args.window} \\
          --step {args.step}
        """
    )


def render_merge_xpclr(args: argparse.Namespace) -> str:
    xpclr_out_base = Path(args.xpclr_out or Path(args.outdir).resolve() / "xpclr_out" / f"{args.prefix}_xpclr")
    merged = Path(args.xpclr_merged or Path(args.outdir).resolve() / "merged_xpclr.txt")
    return slurm_header(args, f"{args.prefix}_merge_xpclr") + dedent(
        f"""\
        XPCLR_DIR="{xpclr_out_base.parent}"
        XPCLR_STEM="$(basename "{xpclr_out_base}")"
        MERGED_XPCLR="{merged}"

        mkdir -p "$(dirname "$MERGED_XPCLR")"
        FIRST_FILE=$(find "$XPCLR_DIR" -maxdepth 1 -type f \\( -name 'Chr*_start*_stop*.xpclr' -o -name "${{XPCLR_STEM}}_*" \\) | sort -V | head -n 1)
        if [[ -z "${{FIRST_FILE:-}}" ]]; then
          echo "No XP-CLR window files found in $XPCLR_DIR" >&2
          exit 1
        fi

        head -n 1 "$FIRST_FILE" > "$MERGED_XPCLR"
        while IFS= read -r f; do
          tail -n +2 "$f"
        done < <(find "$XPCLR_DIR" -maxdepth 1 -type f \\( -name 'Chr*_start*_stop*.xpclr' -o -name "${{XPCLR_STEM}}_*" \\) | sort -V) >> "$MERGED_XPCLR"

        echo "Merged XP-CLR windows into $MERGED_XPCLR"
        """
    )



def render_plot_r(args: argparse.Namespace) -> str:
    fst_prefix = f"{args.prefix}_{Path(args.pop_a).stem}_vs_{Path(args.pop_b).stem}"
    merged = Path(args.xpclr_merged or Path(args.outdir).resolve() / "merged_xpclr.txt")
    chr_len = args.chr_len_file or "chr_length.txt"
    return dedent(
        f"""\
        suppressPackageStartupMessages({{
          library(dplyr)
          library(ggplot2)
        }})

        args <- commandArgs(trailingOnly = TRUE)
        fst_file <- ifelse(length(args) >= 1, args[[1]], "{fst_prefix}.windowed.weir.fst")
        xpclr_file <- ifelse(length(args) >= 2, args[[2]], "{merged}")
        chr_len_file <- ifelse(length(args) >= 3, args[[3]], "{chr_len}")

        plot_fst <- function(fst_file, yvar = "WEIGHTED_FST") {{
          if (!file.exists(fst_file)) {{
            message("Fst file not found: ", fst_file)
            return(invisible(NULL))
          }}
          fst <- read.table(fst_file, header = TRUE, stringsAsFactors = FALSE)
          if (!yvar %in% names(fst)) yvar <- "MEAN_FST"
          if (!yvar %in% names(fst)) {{
            message("No WEIGHTED_FST or MEAN_FST column in ", fst_file)
            return(invisible(NULL))
          }}
          fst2 <- fst %>%
            mutate(CHROM = as.integer(CHROM), BP = BIN_START + (BIN_END - BIN_START) / 2) %>%
            filter(!is.na(.data[[yvar]]), N_VARIANTS > 0) %>%
            arrange(CHROM, BP)
          chr_info <- fst2 %>%
            group_by(CHROM) %>%
            summarize(chr_len = max(BP, na.rm = TRUE), .groups = "drop") %>%
            arrange(CHROM) %>%
            mutate(tot = cumsum(chr_len) - chr_len, center = tot + chr_len / 2)
          fst2 <- fst2 %>%
            left_join(dplyr::select(chr_info, CHROM, tot), by = "CHROM") %>%
            mutate(BP_cum = BP + tot)
          threshold <- quantile(fst2[[yvar]], probs = 0.99, na.rm = TRUE)
          p <- ggplot(fst2, aes(x = BP_cum, y = .data[[yvar]])) +
            geom_point(aes(color = factor(CHROM %% 2)), size = 0.3, alpha = 0.8) +
            scale_color_manual(values = c("grey35", "skyblue3"), guide = "none") +
            scale_x_continuous(breaks = chr_info$center, labels = chr_info$CHROM, expand = expansion(mult = c(0.01, 0.01))) +
            geom_hline(yintercept = threshold, linetype = "dashed", color = "red") +
            labs(x = "Chromosome", y = yvar, title = paste0("Manhattan plot of ", yvar)) +
            theme_bw(base_size = 12) +
            theme(panel.border = element_blank(), panel.grid.major.x = element_blank(), panel.grid.minor.x = element_blank(), plot.title = element_text(hjust = 0.5))
          ggsave("fst_manhattan.png", p, width = 12, height = 4, dpi = 300)
          print(p)
        }}

        plot_xpclr <- function(xpclr_file, chr_len_file) {{
          if (!file.exists(xpclr_file)) {{
            message("Merged XP-CLR file not found: ", xpclr_file)
            return(invisible(NULL))
          }}
          if (!file.exists(chr_len_file)) {{
            message("Chromosome length file not found: ", chr_len_file)
            return(invisible(NULL))
          }}
          xp <- read.table(xpclr_file, header = TRUE, stringsAsFactors = FALSE)
          names(xp) <- tolower(names(xp))
          if (!all(c("chrom", "start", "stop") %in% names(xp))) {{
            message("XP-CLR file must contain chrom/start/stop columns after merging")
            return(invisible(NULL))
          }}
          score_col <- intersect(c("xpclr", "score", "xpclr_score"), names(xp))[1]
          if (is.na(score_col)) {{
            message("XP-CLR score column not found")
            return(invisible(NULL))
          }}
          xp <- xp %>%
            mutate(mid = (start + stop) / 2) %>%
            filter(.data[[score_col]] > 0)
          chr_len <- read.table(chr_len_file, header = TRUE, stringsAsFactors = FALSE)
          names(chr_len) <- tolower(names(chr_len))
          if (!"chrom" %in% names(chr_len)) names(chr_len)[1] <- "chrom"
          if (!"length" %in% names(chr_len)) names(chr_len)[2] <- "length"
          chr_len <- chr_len %>%
            mutate(chrom = as.character(chrom)) %>%
            arrange(as.integer(chrom)) %>%
            mutate(offset = lag(cumsum(length), default = 0))
          xp2 <- xp %>%
            mutate(chrom = as.character(chrom)) %>%
            left_join(chr_len, by = "chrom") %>%
            mutate(global_pos = mid + offset)
          thr_99 <- quantile(xp2[[score_col]], 0.99, na.rm = TRUE)
          p <- ggplot(xp2, aes(x = global_pos, y = .data[[score_col]], color = chrom)) +
            geom_point(alpha = 0.6, size = 0.8) +
            geom_hline(yintercept = thr_99, linetype = "dashed", color = "black") +
            scale_x_continuous(breaks = chr_len$offset + chr_len$length / 2, labels = chr_len$chrom) +
            labs(x = "Chromosome", y = "XP-CLR score", title = "Genome-wide XP-CLR scan") +
            theme_minimal() +
            theme(legend.position = "none", panel.grid.minor = element_blank())
          ggsave("xpclr_manhattan.png", p, width = 12, height = 4, dpi = 300)
          print(p)
        }}

        plot_fst(fst_file)
        plot_xpclr(xpclr_file, chr_len_file)
        """
    )



def render_plot_job(args: argparse.Namespace) -> str:
    fst_prefix = f"{args.prefix}_{Path(args.pop_a).stem}_vs_{Path(args.pop_b).stem}"
    merged = Path(args.xpclr_merged or Path(args.outdir).resolve() / "merged_xpclr.txt")
    chr_len = args.chr_len_file or "chr_length.txt"
    plot_r = Path(args.outdir).resolve() / "scripts" / "06_plot_selection_scan.R"
    return slurm_header(args, f"{args.prefix}_plot") + dedent(
        f"""\
        module load {args.modules_r}

        Rscript "{plot_r}" "{fst_prefix}.windowed.weir.fst" "{merged}" "{chr_len}"
        """
    )


def render_submit_jobs(args: argparse.Namespace) -> str:
    script_dir = Path(args.outdir).resolve() / "scripts"
    return dedent(
        f"""\
        #!/bin/bash
        set -euo pipefail

        SCRIPT_DIR="{script_dir}"
        WORKDIR="{args.workdir}"
        PREFIX="{args.prefix}"
        SUMMARY="${{PREFIX}}.submitted_jobs.tsv"

        if ! command -v sbatch >/dev/null 2>&1; then
          echo "sbatch not found. Use interactive mode or run this submit helper on the Slurm login node." >&2
          exit 1
        fi

        cd "$WORKDIR"
        printf "step\\tjob_id\\tscript\\n" > "$SUMMARY"

        submit_job() {{
          local step="$1"
          local script="$2"
          shift 2
          local script_path="${{SCRIPT_DIR}}/${{script}}"
          local output job_id
          if [[ ! -s "$script_path" ]]; then
            echo "Missing submit script: $script_path" >&2
            exit 1
          fi
          output=$(sbatch "$@" "$script_path")
          job_id=$(awk '{{print $NF}}' <<< "$output")
          printf "%s\\t%s\\t%s\\n" "$step" "$job_id" "$script" >> "$SUMMARY"
          printf "Submitted %s as job %s (%s)\\n" "$step" "$job_id" "$script" >&2
          printf "%s" "$job_id"
        }}

        PREFLIGHT_JOB=$(submit_job preflight 00_preflight_checkpoints.sh)
        BASE_DEP="afterok:${{PREFLIGHT_JOB}}"

        PREPARE_JOB=""
        if [[ "${{SUBMIT_PREPARE_BAMS:-0}}" == "1" ]]; then
          PREPARE_JOB=$(submit_job prepare_bams 01_prepare_bams.sh --dependency="$BASE_DEP")
        fi

        ANGSD_JOB=""
        if [[ "${{SUBMIT_ANGSD:-0}}" == "1" ]]; then
          ANGSD_DEP="$BASE_DEP"
          if [[ -n "$PREPARE_JOB" ]]; then
            ANGSD_DEP="afterok:${{PREPARE_JOB}}"
          fi
          ANGSD_JOB=$(submit_job angsd_diversity_pca 02_angsd_diversity_pca.sh --dependency="$ANGSD_DEP")
        fi

        VCF_JOB=$(submit_job vcf_stats_fst 03_vcf_stats.sh --dependency="$BASE_DEP")
        XPCLR_JOB=$(submit_job xpclr_array 04_xpclr_array.sh --dependency="$BASE_DEP")
        MERGE_JOB=$(submit_job merge_xpclr 05_merge_xpclr.sh --dependency="afterok:${{XPCLR_JOB}}")
        PLOT_JOB=$(submit_job plot_selection_scan 07_plot_selection_scan.sh --dependency="afterok:${{VCF_JOB}}:${{MERGE_JOB}}")

        REPORT_DEPS="${{PREFLIGHT_JOB}}:${{VCF_JOB}}:${{MERGE_JOB}}"
        if [[ -n "$ANGSD_JOB" ]]; then
          REPORT_DEPS="${{REPORT_DEPS}}:${{ANGSD_JOB}}"
        fi
        REPORT_JOB=$(submit_job report_checkpoints 08_report_checkpoints.sh --dependency="afterok:${{REPORT_DEPS}}")

        echo "Submitted selection-scan jobs. Job table: $WORKDIR/$SUMMARY"
        echo "Optional BAM/ANGSD submission: set SUBMIT_PREPARE_BAMS=1 and/or SUBMIT_ANGSD=1 before running this helper."
        """
    )

def render_report(args: argparse.Namespace) -> str:
    fst_prefix = f"{args.prefix}_{Path(args.pop_a).stem}_vs_{Path(args.pop_b).stem}"
    xpclr_base = Path(args.xpclr_out or Path(args.outdir).resolve() / "xpclr_out" / f"{args.prefix}_xpclr")
    merged = Path(args.xpclr_merged or Path(args.outdir).resolve() / "merged_xpclr.txt")
    return slurm_header(args, f"{args.prefix}_report") + dedent(
        f"""\
        PREFIX="{args.prefix}"
        WINDOW="{args.window}"
        FST_PREFIX="{fst_prefix}"
        XPCLR_BASE="{xpclr_base}"
        REGIONS_FILE="{args.xpclr_regions_file}"
        CHROM_FILE="{args.xpclr_chromosomes_file}"
        MERGED_XPCLR="{merged}"
        SUMMARY="${{PREFIX}}.selection_scan_checkpoints.tsv"

        report() {{ printf "%s\\t%s\\n" "$1" "$2" | tee -a "$SUMMARY"; }}
        printf "metric\\tvalue\\n" > "$SUMMARY"

        report "xpclr_region_count" "$(awk 'NF && $1 !~ /^#/ {{n++}} END {{print n+0}}' "$REGIONS_FILE")"
        report "xpclr_chromosome_count" "$(awk 'NF && $1 !~ /^#/ {{n++}} END {{print n+0}}' "$CHROM_FILE")"
        report "xpclr_window_bp" "$WINDOW"
        report "xpclr_step_bp" "{args.step}"
        report "xpclr_ld_cutoff" "{args.ld}"
        report "ld_decay_bp_used" "{args.ld_decay_bp if args.ld_decay_bp is not None else 'NA'}"

        THETA_FILE="${{PREFIX}}.thetasWindow${{WINDOW}}.pestPG"
        if [[ -s "$THETA_FILE" ]]; then
          awk 'BEGIN {{OFS="\t"}}
            NR == 1 {{for (i=1; i<=NF; i++) idx[$i]=i; next}}
            idx["nSites"] && $idx["nSites"] > 0 {{
              n++;
              if (idx["tP"]) sum_p += $idx["tP"] / $idx["nSites"];
              if (idx["tW"]) sum_w += $idx["tW"] / $idx["nSites"];
            }}
            END {{
              print "theta_windows", n+0;
              if (n > 0 && sum_p != "") print "mean_pairwise_theta_per_site", sum_p/n;
              if (n > 0 && sum_w != "") print "mean_watterson_theta_per_site", sum_w/n;
            }}' "$THETA_FILE" | tee -a "$SUMMARY"
        else
          report "theta_status" "missing:$THETA_FILE"
        fi

        FST_FILE="${{FST_PREFIX}}.windowed_fixed.fst"
        if [[ -s "$FST_FILE" ]]; then
          awk 'BEGIN {{OFS="\t"}}
            NR == 1 {{
              for (i=1; i<=NF; i++) if ($i ~ /WEIGHTED_FST|MEAN_FST/) col=i;
              next
            }}
            col && $col != "nan" && $col != "-nan" {{n++; sum += $col; if (n == 1 || $col > max) max=$col}}
            END {{
              print "fst_windows", n+0;
              if (n > 0) {{print "mean_windowed_fst", sum/n; print "max_windowed_fst", max}}
            }}' "$FST_FILE" | tee -a "$SUMMARY"
        else
          report "fst_status" "missing:$FST_FILE"
        fi

        XPCLR_DIR="$(dirname "$XPCLR_BASE")"
        XPCLR_STEM="$(basename "$XPCLR_BASE")"
        if [[ -d "$XPCLR_DIR" ]]; then
          report "xpclr_output_files" "$(find "$XPCLR_DIR" -type f \\( -name "${{XPCLR_STEM}}_*" -o -name 'Chr*_start*_stop*.xpclr' \\) | wc -l | awk '{{print $1}}')"
        else
          report "xpclr_output_files" "0"
        fi
        if [[ -s "$MERGED_XPCLR" ]]; then
          report "xpclr_merged_file" "$MERGED_XPCLR"
          report "xpclr_merged_windows" "$(tail -n +2 "$MERGED_XPCLR" | awk 'NF {{n++}} END {{print n+0}}')"
        else
          report "xpclr_merged_file" "missing:$MERGED_XPCLR"
        fi
        """
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Generate editable Slurm-friendly templates for ANGSD, PLINK/vcftools, checkpoint reporting, and Slurm-array XP-CLR scans."
    )
    parser.add_argument("--outdir", default="selection_scan_run", help="Directory for generated templates.")
    parser.add_argument("--prefix", default="selection_scan", help="Output prefix.")
    parser.add_argument("--workdir", default=str(Path.cwd()), help="Slurm working directory.")
    parser.add_argument("--logdir", default="slurm-log", help="Slurm log directory.")
    parser.add_argument("--time", default="24:00:00", help="Slurm wall time.")
    parser.add_argument("--mem", default="32G", help="Slurm memory.")
    parser.add_argument("--threads", type=positive_int, default=4, help="Threads/tasks per Slurm job.")
    parser.add_argument("--reference", default="reference.fa", help="Reference FASTA.")
    parser.add_argument("--samples-tsv", default="samples.tsv", help="FASTQ sample sheet for BAM preparation.")
    parser.add_argument("--bam-outdir", default="bam", help="Output directory for prepared BAMs.")
    parser.add_argument("--bam-list", default="bam_list.txt", help="BAM list path.")
    parser.add_argument("--vcf", default="input.vcf", help="Input VCF path.")
    parser.add_argument("--pop-a", help="Required: object/target comparison group file with one genotype ID per line.")
    parser.add_argument("--pop-b", help="Required: reference/comparison group file with one genotype ID per line.")
    parser.add_argument("--chr", dest="chrom", help="Required unless --regions-file is supplied: chromosome name/ID for XP-CLR.")
    parser.add_argument("--start", help="Optional XP-CLR start coordinate.")
    parser.add_argument("--stop", help="Optional XP-CLR stop coordinate.")
    parser.add_argument("--regions-file", help="Optional whitespace-delimited XP-CLR regions file: chr start stop.")

    parser.add_argument("--chr-len-file", help="Chromosome length table with columns chromosome and length; enables chromosome-array XP-CLR window loops.")
    parser.add_argument("--chromosomes", help="Chromosomes to scan, e.g. '1-10' or '1,2,3,10'. Used with --chr-len-file for chromosome arrays.")
    parser.add_argument("--cpus-per-task", type=positive_int, default=2, help="Slurm CPUs per task.")
    parser.add_argument("--mail-user", help="Optional Slurm mail user.")
    parser.add_argument("--mail-type", default="ALL", help="Slurm mail type when --mail-user is set.")
    parser.add_argument("--xpclr-merged", help="Merged XP-CLR output path for plotting. Defaults to <outdir>/merged_xpclr.txt.")
    parser.add_argument("--window", type=positive_int, help="Window size. Default is 25000 unless --auto-window is used.")
    parser.add_argument("--step", type=positive_int, help="Step size. Default is 5000 unless --auto-window is used.")
    parser.add_argument("--auto-window", action="store_true", help="Choose window/step from --ld-decay-bp.")
    parser.add_argument("--ld-decay-bp", type=positive_int, help="Empirical LD-decay distance in bp at the chosen r2 threshold.")
    parser.add_argument("--ld-window-factor", type=float, default=5.0, help="Multiplier from LD-decay bp to XP-CLR window size.")
    parser.add_argument("--step-fraction", type=float, default=0.2, help="Auto step as fraction of auto window.")
    parser.add_argument("--min-window", type=positive_int, default=25000, help="Minimum auto-selected XP-CLR window size.")
    parser.add_argument("--min-step", type=positive_int, default=1000, help="Minimum auto-selected XP-CLR step size.")
    parser.add_argument("--round-window-to", type=positive_int, default=1000, help="Round auto-selected window/step up to this bp quantum.")
    parser.add_argument("--ld", default="0.7", help="XP-CLR LD cutoff.")
    parser.add_argument("--max-snps", type=positive_int, default=200, help="XP-CLR max SNPs per window.")
    parser.add_argument("--min-snps", type=positive_int, default=200, help="XP-CLR min SNPs per window.")
    parser.add_argument("--xpclr-out", help="Full XP-CLR output base prefix. Array tasks append region labels.")
    parser.add_argument("--xpclr-chunk-size", type=positive_int, default=7000000, help="Outer XP-CLR chromosome-window size for heavy scans, or chunk size for generated region arrays. Use 0 to keep one region.")
    parser.add_argument("--xpclr-chunk-overlap", type=nonnegative_int, help="Overlap between generated chunks. Default equals XP-CLR window size.")
    parser.add_argument("--array-concurrency", type=positive_int, default=8, help="Slurm array concurrency cap.")
    parser.add_argument("--min-mapq", type=positive_int, default=30, help="ANGSD minimum mapping quality.")
    parser.add_argument("--min-q", type=positive_int, default=20, help="ANGSD minimum base quality.")
    parser.add_argument("--min-ind", type=positive_int, default=6, help="ANGSD minimum individuals.")
    parser.add_argument("--gl-model", default="2", help="ANGSD genotype likelihood model.")
    parser.add_argument("--snp-pval", default="2e-6", help="ANGSD SNP p-value threshold.")
    parser.add_argument("--min-maf", default="0.05", help="ANGSD minimum MAF for PCA.")
    parser.add_argument("--modules-align", default="bwa samtools picard", help="Modules for BAM preparation.")
    parser.add_argument("--modules-angsd", default="samtools angsd", help="Modules for ANGSD.")
    parser.add_argument("--modules-vcf", default="plink vcftools", help="Modules for VCF stats.")
    parser.add_argument("--modules-xpclr", default="xpclr/1.1", help="Modules for XP-CLR.")
    parser.add_argument("--modules-report", default="bcftools", help="Modules for checkpoint reporting.")
    parser.add_argument("--modules-r", default="R", help="Module for R plotting jobs.")
    parser.add_argument("--force", action="store_true", help="Overwrite existing generated files.")
    return parser.parse_args()


def validate_required_scan_inputs(args: argparse.Namespace) -> None:
    missing = []
    if not args.pop_a:
        missing.append("--pop-a: genotype-ID file for comparison group A/object/target")
    if not args.pop_b:
        missing.append("--pop-b: genotype-ID file for comparison group B/reference/comparison")
    if not args.chrom and not args.regions_file and not args.chromosomes and not args.chr_len_file:
        missing.append("--chr, --regions-file, --chromosomes, or --chr-len-file: chromosome information for the scan")
    if missing:
        raise SystemExit("Required selection-scan inputs missing:\n- " + "\n- ".join(missing))


def main() -> int:
    args = parse_args()
    validate_required_scan_inputs(args)
    args.xpclr_chromosomes = resolve_chromosomes(args)
    if args.xpclr_chunk_size == 0:
        args.xpclr_chunk_size = None
    resolve_windowing(args)

    outdir = Path(args.outdir)
    script_dir = outdir / "scripts"
    script_dir.mkdir(parents=True, exist_ok=True)

    region_path, region_count = build_regions(args, outdir)
    chrom_path, chrom_count = build_chromosome_file(args, outdir)
    args.xpclr_regions_file = str(region_path)
    args.xpclr_region_count = region_count
    args.xpclr_chromosomes_file = str(chrom_path)
    args.xpclr_chromosome_count = chrom_count

    files = {
        "00_preflight_checkpoints.sh": render_preflight(args),
        "01_prepare_bams.sh": render_prepare_bams(args),
        "02_angsd_diversity_pca.sh": render_angsd(args),
        "03_vcf_stats.sh": render_vcf_stats(args),
        "04_xpclr_array.sh": render_xpclr_array(args),
        "05_merge_xpclr.sh": render_merge_xpclr(args),
        "06_plot_selection_scan.R": render_plot_r(args),
        "07_plot_selection_scan.sh": render_plot_job(args),
        "08_report_checkpoints.sh": render_report(args),
        "09_submit_jobs.sh": render_submit_jobs(args),
    }

    for filename, content in files.items():
        path = script_dir / filename
        if path.exists() and not args.force:
            raise SystemExit(f"{path} exists; rerun with --force to overwrite")
        if filename.endswith(".sh"):
            write_executable(path, content)
        else:
            path.write_text(content, encoding="utf-8")

    print(f"Wrote {len(files)} templates to {script_dir}")
    print(f"Wrote {region_count} XP-CLR regions to {region_path}")
    print(f"Wrote {chrom_count} XP-CLR chromosomes to {chrom_path}")
    print(f"XP-CLR window={args.window}, step={args.step}, LD cutoff={args.ld}")
    print(f"Review paths, module names, sample lists, resources, checkpoints, and Slurm array limits; then submit with {script_dir / '09_submit_jobs.sh'} unless interactive mode was requested.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
