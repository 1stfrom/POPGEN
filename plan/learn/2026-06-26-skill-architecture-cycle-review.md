# Learner Cycle Review: POPGEN Skill Architecture

**Learner:** Learner agent
**Date:** 2026-06-26
**Cycle:** popgen-skill-architecture (Cycle 1 in this project)
**Commits:** pre-commit (all changes staged, not yet committed)
**Prior cycles:** None — this is the first DBTL cycle in the POPGEN project

## Workflow Summary

| Stage | Agent | What happened |
|-------|-------|---------------|
| Design | Designer | Produced 4-position debate plan covering maturity tiers, test pyramid, adoption rings, and cross-skill architecture. Human reviewed, answered 6 open questions inline. Designer revised plan. |
| Build | Builder | 6-phase implementation: maturity spec, test pyramid with toy fixtures, review workflow, adoption ring docs, publication checklist, skill catalog. 20+ files created, 1 existing file (README) modified, no code changes. |
| Test | Tester | 8 test checks across 7 areas. 97/97 assertions passed. Zero drift detected. 2 minor cosmetic fixes applied (MAF checkbox, MATURITY.md toy status). |
| Learn | Learner | This review. |

## What Worked

1. **Designer debate format surfaced real decisions.** The 4-position debate (maturity gates vs. test breadth vs. community adoption vs. cross-skill architecture) forced 6 concrete questions that the human answered with clear direction. Without the debate, the "publication-quality skill" goal would have remained vague.
   - Evidence: `plan/design/2026-06-26-popgen-skill-architecture.md`, "Human Decisions" section

2. **Human's "defer restructuring" decision prevented premature abstraction.** The design proposed a unified `skills/` directory. The human said "restructure after ~10 skills." This kept the Builder's scope focused and avoided a large migration with only 2 skills.
   - Evidence: Human Decision #6, Builder plan Phase 1-6 all work within existing structure

3. **Toy test pattern validated immediately.** The generate-fixtures → run-generator → verify-outputs pattern was built, run from clean state, and passed 9/9 on Mac — all within the Build phase. Tester independently re-ran from clean state and confirmed.
   - Evidence: `Selection_scan/tests/toy/run_toy_tests.sh`, Tester T4

4. **Zero drift in a 6-phase build.** Builder produced exactly what the design specified, with no scope expansion, no silent fixes, and no skipped phases. This contrasts with prior greenagent cycles where Builder skipped Phase 5 close-out (see KB: `builder-phase5-closeout-checklist`).
   - Evidence: Tester T7, drift report "0 DRIFT"

5. **Tester caught stale documentation before it shipped.** MATURITY.md was written in Phase 1 saying "Toy: Not built" but by Phase 2 toy tests existed and passed. Tester flagged it, Builder fixed it. Small catch, but exactly the kind of thing that erodes trust if left.
   - Evidence: Tester T3 WARN, drift report Finding #2

## What Drifted

Nothing. First clean cycle in this project.

The Tester's grep-based tier count (T2, finding "9 instead of 5") was a test methodology artifact — `grep -c '"name":'` counted adoption ring names too. JSON parsing confirmed 5 tiers. This is a Tester self-correction, not a build drift.

## What Surprised

1. **The human's inline review style was efficient.** Instead of a separate review document, the human answered all 6 open questions as bullet points directly below each question in the design file. This meant the Designer could revise in-place without a separate review artifact. This is faster than the formal cycle-chat/decision-record pattern used in other greenagent projects.

2. **Publication checklist revealed 7 gaps in the existing skill.** The selection-scan skill produces raw data but lacks top-N candidate extraction, cross-method overlap analysis, diversity track plots, PCA plot generation, and per-chromosome summaries. The skill appears more complete than it is for paper-writing purposes.
   - Evidence: `Selection_scan/Claude/run-selection-scan/references/publication_checklist.md`, "Gaps to Address" section

3. **The DBTL plan/ directory convention worked across all 4 roles on first use.** `plan/design/`, `plan/build/`, `plan/test/`, `plan/learn/` — each role wrote to its own directory with `YYYY-MM-DD-` naming without confusion. The convention was self-documenting.

## Cross-Cycle Patterns

| Pattern | Cycle 1 (this) | Prior greenagent cycles | Trend |
|---------|----------------|------------------------|-------|
| Builder Phase 5 skipped | Not skipped | Skipped in 2/3 cycles | Improved — possibly because plan was explicit |
| Tester finds stale docs | 1 instance (MATURITY.md) | Consistent finding | Stable — Builder writes docs before code exists |
| Human inline review | Used successfully | Not used (formal cycle-chat) | New — worth monitoring |
| Zero drift | Yes | Rare (1/3 cycles) | Improved — possibly first-cycle discipline |

## Promotion Candidates

### Candidate 1: Skill Maturity Ladder Pattern (NEW)

- **What:** A 5-tier maturity ladder (SKETCH → PROTOTYPE → VALIDATED → REVIEWED → PUBLISHED) with test-layer gates and adoption-ring requirements for research agent skills.
- **Evidence:** This cycle — designed, implemented, tested with zero drift. Maturity spec at `.greenagent/policies/skill-maturity.yaml`, MATURITY.md template at `doc/MATURITY-TEMPLATE.md`.
- **Existing knowledge:** `research-skill-template-pattern` covers skill directory structure but not maturity lifecycle. `role-scoped-skill-pack-pattern` covers greenagent skill packs but not research skill quality tiers.
- **Proposal:** Promote as a new global knowledge entry: `skill-maturity-ladder-pattern`. Describes the tier/ring/test-layer framework for any research skill repo.
- **Scope:** Project-scoped for now. Needs application in a second project before global promotion.
- **Status:** Candidate — needs human approval.

### Candidate 2: Toy Test Fixture Pattern for Research Skills (NEW)

- **What:** A reusable pattern for Layer 1 (toy) testing of research pipeline generators: Python fixture generator → shell test runner → verify script generation without requiring the full tool stack (Slurm, domain tools).
- **Evidence:** This cycle — `generate_toy_data.py` + `run_toy_tests.sh` passed 9/9 on Mac without Slurm, bcftools, plink, or xpclr installed. Tester confirmed clean-state reproducibility.
- **Existing knowledge:** No existing entry covers toy testing for research skills. `tester-drift-report-format` covers Tester output format but not test infrastructure.
- **Proposal:** Promote as project-scoped knowledge: `toy-test-fixture-pattern-for-research-skills`. Template: generate small simulated data → run the generator/pipeline tool → verify outputs structurally.
- **Scope:** Project-scoped. Could become global after application to genomic-selection and one more skill.
- **Status:** Candidate — needs human approval.

### Candidate 3: Domain Expert Review Checklist Pattern (NEW)

- **What:** A structured review checklist (7 sections, 3 verdicts) submitted as a GitHub PR for domain expert validation of research agent skills.
- **Evidence:** This cycle — checklist template created at `Selection_scan/review/checklist-template.md` with 33 checkboxes covering scientific validity, methods, parameters, outputs, species applicability, edge cases, and reproducibility. Tester validated completeness (19/19 PASS).
- **Existing knowledge:** `unresolved-design-disagreements-must-route-to-human` covers routing decisions to humans but not structured expert review of completed artifacts.
- **Proposal:** Promote as project-scoped knowledge: `domain-expert-review-checklist-pattern`. The 7-section structure is generalizable beyond selection scan.
- **Scope:** Project-scoped. Needs at least one actual domain expert review before global promotion.
- **Status:** Candidate — needs human approval.

### Prior Candidate Status

No prior candidates — first cycle.

## Next-Step Plan

### For Designer

- Design the next popgen skill (when the human decides which analysis to tackle). Use this cycle's debate plan structure as a template — the 4-position format + inline human review worked well.
- When designing, reference the publication checklist gaps: top-N candidate extraction and cross-method overlap are strong candidates for skill features or shared utilities.

### For Builder

- **Immediate**: Address the 7 publication-artifact gaps identified in `publication_checklist.md` as a follow-up DBTL cycle. Priority candidates: top-N candidate table, cross-method overlap, and pi/diversity track plot.
- **Next skill**: When a second skill is designed, apply the same Phase 1-6 structure. Reuse `MATURITY-TEMPLATE.md` and the toy test pattern.
- **Sorghum testing**: To advance selection-scan to T2 VALIDATED, run the pipeline on a sorghum dataset on HCC and record results in `Selection_scan/tests/production/run_records/`.

### For Tester

- When the Builder addresses publication-artifact gaps, re-run the verification suite with additional checks on figure quality (DPI, font size, axis labels for journal submission).
- When sorghum production run is available, verify that MATURITY.md is updated honestly and that the species-tested table reflects actual results.

### For Learner

- After the next DBTL cycle, compare velocity: did the second cycle go faster with the maturity/test/review infrastructure in place?
- Track whether the inline human review pattern continues or whether formal cycle-chat is needed for more complex designs.
- Monitor the 3 promotion candidates: if a second skill successfully uses the maturity ladder, toy test pattern, or review checklist, propose global promotion.

## Human Input Needed

1. **Approve or revise the 3 promotion candidates** above. All are proposed as project-scoped (not global yet). Approval adds them to project knowledge; rejection defers with a 7-day cool-down.

2. **Next skill priority**: Which popgen analysis should become the second skill? This determines whether the Learner can test cross-skill pattern reuse. Candidates from the field: LD decay estimation, population structure (PCA/ADMIXTURE), GWAS, demographic inference.

3. **Sorghum data availability**: Is there a sorghum VCF + population lists ready for a production test of the selection-scan skill? This is the main blocker for T2 promotion.
