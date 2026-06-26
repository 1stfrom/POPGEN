# AI Agent Rules

This is the canonical instruction file for AI coding assistants working on this project.

## Human-In-The-Loop

This is a human-in-the-loop research project. When your work affects research direction, methodology, or data interpretation, pause and flag the decision for human review before proceeding.

## Read First

Before major work, review:

1. `README.md`
2. `MEMORY.md`
3. `doc/PROJECT_STATUS.md`
4. `doc/DECISIONS.md`
5. `doc/DATA_PROVENANCE.md`
6. `doc/REVIEW_QUEUE.md`

After meaningful work, update the relevant file in `doc/`. After each meaningful commit, append one record to `doc/DAILY_LOG.md`.

## Coding Preferences

- Prefer R and Python.
- Keep code documented, reproducible, and human readable.
- Favor clear naming over short clever names.
- Keep scripts runnable from the project root.
- Put assumptions, inputs, outputs, and parameters near the top of each script.
- Record random seeds and runtime details.

## Directory Conventions

- `data/` — source data and small tracked reference files
- `largedata/` — files over 100 MB, kept out of Git
- `cache/` — rebuildable intermediates
- `lib/` — reusable helper code
- `profiling/` — main exploratory notebooks and literate analysis
- `graphs/` — figures and visualization outputs
- `reports/` — rendered outputs for review
- `plan/` — agent-authored plans awaiting human review
- `doc/` — status, decisions, environment notes, and logs

## Version Control

- Do not commit files larger than 100 MB.
- When a method changes, record the change in `doc/DECISIONS.md`.
- When a task ends, leave a concrete next step in `doc/PROJECT_STATUS.md`.
