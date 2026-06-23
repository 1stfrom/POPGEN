# POPGEN Codex Skills

This repository shares Codex skills for population genetics workflows.

## Available skills

- `run-selection-scan`: build LD-aware population-genetic selection scan pipelines with ANGSD, PLINK, vcftools, XP-CLR, checkpoint reports, and Slurm-array XP-CLR jobs.

## Install in Codex

In a Codex thread, ask:

```text
Use $skill-installer to install https://github.com/1stfrom/POPGEN/tree/main/run-selection-scan
```

Or run the installer helper directly when available:

```bash
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo 1stfrom/POPGEN \
  --path run-selection-scan
```

Restart Codex after installing so the new skill is picked up.

## Use

After installation, invoke the skill as `$run-selection-scan`, for example:

```text
Use $run-selection-scan to generate an LD-aware XP-CLR selection scan pipeline for my VCF, two population lists, and Slurm cluster.
```

The skill itself lives in `run-selection-scan/`; that folder is the installable unit.
