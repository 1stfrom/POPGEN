#!/usr/bin/env python3
"""Generate simulated toy VCF and supporting files for Layer 1 tests."""

from __future__ import annotations

import random
from pathlib import Path

OUTDIR = Path(__file__).parent
NUM_SAMPLES = 20
NUM_SNPS_PER_CHR = 250
CHROMOSOMES = {"1": 5000000, "2": 3000000}
SEED = 42


def generate_vcf(path: Path) -> list[str]:
    random.seed(SEED)
    sample_ids = [f"SAMPLE_{i:03d}" for i in range(1, NUM_SAMPLES + 1)]

    lines = [
        "##fileformat=VCFv4.2",
        '##FORMAT=<ID=GT,Number=1,Type=String,Description="Genotype">',
        "#CHROM\tPOS\tID\tREF\tALT\tQUAL\tFILTER\tINFO\tFORMAT\t" + "\t".join(sample_ids),
    ]

    for chrom, length in CHROMOSOMES.items():
        positions = sorted(random.sample(range(1, length), NUM_SNPS_PER_CHR))
        for pos in positions:
            genotypes = []
            for _ in sample_ids:
                allele1 = random.choice(["0", "1"])
                allele2 = random.choice(["0", "1"])
                genotypes.append(f"{allele1}/{allele2}")
            lines.append(f"{chrom}\t{pos}\t.\tA\tT\t100\tPASS\t.\tGT\t" + "\t".join(genotypes))

    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return sample_ids


def generate_pop_files(sample_ids: list[str], outdir: Path) -> None:
    pop_a = sample_ids[:10]
    pop_b = sample_ids[10:]
    (outdir / "pop_a.txt").write_text("\n".join(pop_a) + "\n", encoding="utf-8")
    (outdir / "pop_b.txt").write_text("\n".join(pop_b) + "\n", encoding="utf-8")


def generate_chr_length(outdir: Path) -> None:
    lines = ["chromosome\tlength"]
    for chrom, length in CHROMOSOMES.items():
        lines.append(f"{chrom}\t{length}")
    (outdir / "chr_length.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    sample_ids = generate_vcf(OUTDIR / "toy.vcf")
    generate_pop_files(sample_ids, OUTDIR)
    generate_chr_length(OUTDIR)
    print(f"Generated toy fixtures in {OUTDIR}")
    print(f"  {NUM_SAMPLES} samples, {NUM_SNPS_PER_CHR * len(CHROMOSOMES)} SNPs across {len(CHROMOSOMES)} chromosomes")


if __name__ == "__main__":
    main()
