# POPGEN Agent Skills

This repository shares agent skills for population genetics workflows, including Codex and Claude Code versions.

## Available skills

- `run-selection-scan`: build LD-aware population-genetic selection scan pipelines with ANGSD, PLINK, vcftools, XP-CLR, checkpoint reports, and Slurm-array XP-CLR jobs.

## Install in Claude Code

This repository includes a project skill at `.claude/skills/run-selection-scan`. To use it in Claude Code for this repo:

```bash
git clone https://github.com/1stfrom/POPGEN.git
cd POPGEN
claude
```

Then invoke:

```text
/run-selection-scan generate an LD-aware XP-CLR pipeline for my VCF and two population lists
```

To install it as a personal Claude Code skill available in all projects:

```bash
mkdir -p ~/.claude/skills
cp -R .claude/skills/run-selection-scan ~/.claude/skills/run-selection-scan
```

Claude Code uses `/run-selection-scan` for this version.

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
