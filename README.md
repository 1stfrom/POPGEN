# POPGEN Agent Skills

This repository shares agent skills for population genetics workflows. Each skill has a topic-level root directory with tool-specific packages underneath.

## Repository layout

```text
Selection_scan/
  Claude/
    run-selection-scan/
  Codex/
    run-selection-scan/
```

## Available skills

- `Selection_scan`: LD-aware population-genetic selection scan pipelines with ANGSD, PLINK, vcftools, XP-CLR, checkpoint reports, and Slurm-array XP-CLR jobs.

## Claude Code

Claude Code uses `/run-selection-scan`. Install the Claude package into a project:

```bash
git clone https://github.com/1stfrom/POPGEN.git
cd your-analysis-project
mkdir -p .claude/skills
cp -R /path/to/POPGEN/Selection_scan/Claude/run-selection-scan .claude/skills/run-selection-scan
claude
```

Or install it as a personal Claude Code skill available in all projects:

```bash
git clone https://github.com/1stfrom/POPGEN.git
mkdir -p ~/.claude/skills
cp -R POPGEN/Selection_scan/Claude/run-selection-scan ~/.claude/skills/run-selection-scan
```

Invoke it in Claude Code with:

```text
/run-selection-scan generate an LD-aware XP-CLR pipeline for my VCF and two population lists
```

## Codex

Codex uses `$run-selection-scan`. Install with the skill installer:

```text
Use $skill-installer to install https://github.com/1stfrom/POPGEN/tree/main/Selection_scan/Codex/run-selection-scan
```

Or run the installer helper directly when available:

```bash
python ~/.codex/skills/.system/skill-installer/scripts/install-skill-from-github.py \
  --repo 1stfrom/POPGEN \
  --path Selection_scan/Codex/run-selection-scan
```

Restart Codex after installing so the new skill is picked up.

Invoke it in Codex with:

```text
Use $run-selection-scan to generate an LD-aware XP-CLR selection scan pipeline for my VCF, two population lists, and Slurm cluster.
```
