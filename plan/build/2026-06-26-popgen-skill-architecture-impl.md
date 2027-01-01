# Implementation Plan: POPGEN Skill Architecture

Date: 2026-06-26
Primary role: Builder
Approved design: `plan/design/2026-06-26-popgen-skill-architecture.md`
Status: draft for human approval — DO NOT IMPLEMENT until approved

## Design Summary

Build the maturity ladder, test pyramid, adoption ring infrastructure, and domain expert review workflow for the POPGEN skill repo. Work within the current repo structure (no restructuring). Dual compute targets: UNL HCC (Slurm) and local Mac. Species scope: grass crops (maize, sorghum).

## Phase 1: Maturity Ladder Specification

**Goal**: Define the tier system so every skill has a clear maturity level and promotion path.

**Deliverables**:

1.1. Create `.greenagent/policies/skill-maturity.yaml` — YAML schema defining:
  - 5 tiers (SKETCH, PROTOTYPE, VALIDATED, REVIEWED, PUBLISHED)
  - Gate requirements per tier (test layers required, adoption ring, reviewer sign-off)
  - Promotion workflow (Learner proposes → human approves → promotion-history updated)

1.2. Create `Selection_scan/MATURITY.md` — initial assessment:
  - Current tier: Tier 1 (PROTOTYPE)
  - Evidence: working code, tested on maize temperate/tropical dataset
  - Next promotion requirements: toy + benchmark tests passing, tested on sorghum, used by ≥2 lab members

1.3. Create a `MATURITY-TEMPLATE.md` in `doc/` for future skills to copy.

**Constraints**:
- No new tiers beyond the 5 defined in the design
- Promotion tracked through greenagent's existing promotion-history pipeline

## Phase 2: Test Pyramid Framework

**Goal**: Create the test directory structure and runner infrastructure for the selection-scan skill.

**Deliverables**:

2.1. Create `Selection_scan/tests/` directory structure:
  ```
  Selection_scan/tests/
    toy/
      README.md           # What this layer tests, how to run
      fixtures/           # Simulated small VCF, pop lists, chr table
      expected/           # Expected outputs for comparison
      run_toy_tests.sh    # Runner script (local Mac compatible)
    benchmark/
      README.md
      datasets.md         # Links to known-answer public datasets
      expected/
      run_benchmark_tests.sh
    production/
      README.md
      run_records/        # HCC run logs, Slurm job summaries
    adversarial/
      README.md
      cases/              # Edge case definitions
  ```

2.2. Build Layer 1 (TOY) test fixtures for selection-scan:
  - Simulated VCF with ~500 markers, 2 chromosomes, 20 samples (10 per population)
  - Two population-list files (pop_a.txt, pop_b.txt)
  - Chromosome-length file
  - Expected: the generator script produces valid Slurm scripts without errors
  - Expected: preflight checkpoint script counts match fixture dimensions
  - Runner script works on local Mac (no Slurm required — validates script generation, not execution)

2.3. Define Layer 2 (BENCHMARK) dataset requirements:
  - Document candidate known-answer datasets for selection scan (e.g., published maize/sorghum selection scan results with expected XP-CLR peaks)
  - Define pass/fail criteria: top-1% XP-CLR windows overlap known selected regions

2.4. Create test runner entry point:
  - `Selection_scan/tests/run_tests.sh` — runs Layer 1 by default, accepts `--layer benchmark|production|adversarial` flag
  - Reports pass/fail per test case
  - Exits non-zero on any failure

**Constraints**:
- Toy fixtures must be small enough to commit to git (<1 MB total)
- Test runners must work on Mac (no Slurm dependency for Layer 1)
- Layer 3 (PRODUCTION) is run records only — no automated runner (requires HCC access)
- Layer 4 (ADVERSARIAL) starts as documented cases, automated later

## Phase 3: Domain Expert Review Workflow

**Goal**: Create the structured checklist and GitHub PR workflow for domain expert review.

**Deliverables**:

3.1. Create `Selection_scan/review/checklist-template.md`:
  - Sections: Scientific Validity, Statistical Methods, Parameter Defaults, Output Interpretation, Species Applicability, Edge Cases
  - Each section has specific yes/no questions with space for comments
  - Reviewer identification fields (name, affiliation, expertise area, date)
  - Final verdict: APPROVE / APPROVE WITH CHANGES / REQUEST REVISION

3.2. Create `doc/REVIEW_PROCESS.md`:
  - How to request a review (create GitHub issue from template)
  - How to submit a review (fill checklist, open PR against `review/` directory)
  - How review outcome maps to adoption ring progression
  - Template for the GitHub issue

3.3. Create `.github/ISSUE_TEMPLATE/skill-review-request.md`:
  - Pre-filled issue template for requesting domain expert review
  - Fields: skill name, current tier, target tier, reviewer requested, datasets tested on

**Constraints**:
- Checklist must be completable without running the skill (reviewer reads outputs and methods)
- Review artifacts stored in the skill's `review/` directory

## Phase 4: Adoption Ring Documentation

**Goal**: Define documentation requirements per ring so skills have a clear path to broader adoption.

**Deliverables**:

4.1. Create `doc/ADOPTION_RINGS.md`:
  - Ring 0 (DEVELOPER): minimum requirements (working SKILL.md, at least one successful run)
  - Ring 1 (LAB): README with installation for both Claude Code and Codex, example command, expected output sample, at least one non-author lab member has run it
  - Ring 2 (COLLABORATOR): user guide, bundled example dataset, GitHub issue tracker active, tested on ≥2 grass species (maize + sorghum)
  - Ring 3 (PUBLIC): domain expert sign-off via checklist PR, versioned GitHub release, citable reference (DOI or preprint), compute-environment docs (HCC + Mac)

4.2. Assess current adoption ring for selection-scan:
  - Current ring: Ring 0 (developer-only)
  - Gap to Ring 1: needs non-author lab member to run it, needs example output sample

**Constraints**:
- Adoption rings are informational labels, not enforced by code
- Ring progression is human-assessed, tracked in MATURITY.md

## Phase 5: Publication Artifact Support

**Goal**: Ensure the selection-scan skill produces paper-ready outputs.

**Deliverables**:

5.1. Audit current selection-scan outputs for publication readiness:
  - Manhattan plots (Fst, XP-CLR): check resolution, axis labels, color, threshold lines
  - Checkpoint tables: check if they map to methods-section reporting requirements
  - Identify gaps: what a reviewer would expect in a selection-scan paper that the skill doesn't produce

5.2. Create `Selection_scan/Claude/run-selection-scan/references/publication_checklist.md`:
  - Checklist mapping skill outputs to typical paper sections:
    - Methods: sample sizes, scan parameters, software versions, window sizes
    - Results: Manhattan plots, top-N candidate regions table, overlap with known genes
    - Supplementary: full scan results, QC metrics, parameter sensitivity

**Constraints**:
- No code changes to the generator in this phase — document gaps only
- Actual output improvements are a separate DBTL cycle

## Phase 6: Skill Catalog and Maturity Badges

**Goal**: Update README.md with a skill catalog showing maturity status.

**Deliverables**:

6.1. Update `README.md` skill listing to include:
  - Maturity tier badge per skill (Tier 0-4)
  - Adoption ring indicator (Ring 0-3)
  - Test coverage indicator (which layers pass)
  - Compute targets (HCC, Mac, or both)

6.2. Format example:
  ```
  | Skill | Tier | Ring | Tests | Targets |
  |-------|------|------|-------|---------|
  | selection-scan | T1: PROTOTYPE | R0: DEV | toy: ❌ | HCC, Mac |
  | genomic-selection | T0: SKETCH | R0: DEV | — | HCC |
  ```

**Constraints**:
- Badges are text-based in the README, not image badges
- Keep the catalog accurate — do not inflate maturity levels

## Dependencies Between Phases

```
Phase 1 (maturity spec) ← no dependencies, start here
Phase 2 (test pyramid)  ← depends on Phase 1 (needs tier definitions for gate requirements)
Phase 3 (review workflow) ← independent of Phase 2, can parallel with Phase 2
Phase 4 (adoption docs) ← depends on Phase 1 (references tier requirements)
Phase 5 (pub artifacts) ← independent, can parallel with Phase 2-4
Phase 6 (catalog)       ← depends on Phase 1 + Phase 4 (needs tier + ring definitions)
```

Parallel execution possible: Phases 2+3+5 can run concurrently after Phase 1 completes.

## Drift Recording

Any deviation from the approved design during implementation will be recorded in `.greenagent/agents/builder/memory/drift-notes.md` with:
- What changed and why
- Whether the drift is cosmetic, methodological, or scope-affecting
- Whether it needs Designer review

## Tester Handoff Contract

After all phases complete and self-test:
- Tester validates that MATURITY.md accurately reflects the selection-scan skill's current state
- Tester runs the Layer 1 toy tests independently on Mac
- Tester reviews the domain expert checklist for completeness against published selection-scan papers
- Tester confirms adoption ring assessment is honest (not inflated)

## Human Approval Required

This plan does NOT authorize implementation. Awaiting human approval before any phase begins.

Estimated scope: ~20 files created/modified, no existing code changed in Phase 1-6.
