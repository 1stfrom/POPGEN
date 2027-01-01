# Debate Plan: Publication-Quality POPGEN Skill Architecture

Date: 2026-06-26
Primary role: Designer
Supporting roles: Builder, Tester, Learner
Status: human-reviewed, approved with revisions 2026-06-26

## Classification

- Primary role: Designer.
- Supporting roles: Builder implements the skill framework and individual skills; Tester validates at each scale tier; Learner captures cross-skill patterns and promotes reusable knowledge.
- Phase order: Designer debate and design first, then Builder phased implementation, Tester validation at each maturity tier, Learner extraction after each DBTL cycle.
- Human-review gates: research-direction, methodology, data-use, design-approval-before-build, skill-promotion-approval.
- Next artifact: One-page design → Builder handoff for phased implementation.

## User Input Retained

> "Let's make a debating plan to make a reusable, high quality, publication level skill sets. Make a comprehensive design, a guiding architecture. We want to continuously evolve the skill, test it at small scale, large dataset, or even production scale. By one user in the lab, multiple users even including users outside the lab, and then by domain expert's review, comment, or confirmation."

## Problem

The POPGEN repo currently has one mature skill (`run-selection-scan`) implemented for two agent platforms (Claude Code, Codex) plus a global genomic-selection skill pack in greenagent. These skills work but lack:

1. **No maturity lifecycle** — a skill is either "exists" or "doesn't exist." There is no progression from prototype → validated → peer-reviewed → published.
2. **No scale-tier testing** — the selection-scan skill was developed on one dataset (maize temperate/tropical). There is no systematic way to test on toy data, different species, large-scale production data, or adversarial edge cases.
3. **No multi-user adoption path** — skills are installed manually by copying directories. There is no feedback collection, no structured way for external users to report issues, and no domain-expert review process.
4. **No cross-skill architecture** — selection scan and genomic selection are independent. They share no common data contracts, no shared QC patterns, no unified chromosome/population/marker infrastructure.
5. **No publication artifact pipeline** — research skills should produce reproducible, citable artifacts. Currently there is no mapping from skill outputs to publication figures, supplementary tables, or methods sections.

## Debate

### Position 1: Maturity-Gated Skill Ladder

Perspective: Software engineering / release management

Position: Model skills after software release channels. Each skill moves through defined maturity tiers with explicit gates between them: `draft → dev → beta → stable → published`. Only `stable` and `published` skills are recommended to external users.

Assumptions:
- Quality is best enforced by gates, not guidelines
- Users outside the lab need stable, well-documented interfaces
- The overhead of maturity tiers is worth the reliability guarantee

Concerns:
- Too much ceremony for a research lab — skills may languish at `draft` because nobody runs the promotion checklist
- Research moves fast; by the time a skill reaches `published`, the methodology may have been superseded
- The genomic-selection skill already has a DBTL-based knowledge promotion pipeline in greenagent; adding another tier system may create confusion about which promotion path applies

### Position 2: Test-Tier Scaling Pyramid

Perspective: Reproducibility / statistical rigor

Position: Instead of gates on skill maturity, gate on test coverage breadth. A skill is only as trustworthy as the diversity of datasets and scenarios it has been validated on. Define a testing pyramid: toy (simulated, <1000 markers, seconds to run), benchmark (known-answer published datasets, minutes), production (real lab data, hours on HCC), and adversarial (edge cases, missing data, mismatched IDs, wrong species).

Assumptions:
- The primary failure mode is skills that work on one dataset but silently produce garbage on another
- Simulated/toy data can be generated programmatically as fixtures alongside each skill
- Known-answer benchmark datasets exist for most popgen methods (e.g., HapMap, 1000 Genomes subset, published selection scan results)

Concerns:
- Generating good toy data for popgen is itself a research problem (realistic LD, population structure, selection signals)
- Running production-scale tests on HCC has real compute costs; can't do this on every commit
- Benchmark datasets may not exercise the Slurm integration, which is where many real bugs live

### Position 3: Community-Driven Adoption Rings

Perspective: User adoption / domain expertise

Position: Structure adoption as concentric rings: Ring 0 (developer — you), Ring 1 (lab members), Ring 2 (collaborators and trusted external users), Ring 3 (public release with domain expert endorsement). Each ring adds feedback mechanisms and documentation requirements. Ring 3 requires at least one domain expert who is not a co-developer to confirm the skill produces scientifically valid results.

Assumptions:
- Domain expert review is the highest-value quality signal and cannot be automated
- Lab members will find bugs that automated tests miss (wrong defaults for their species, confusing parameter names, missing documentation)
- External users need installation guides, example datasets, and expected-output comparisons
- A GitHub-based review process (issues, PRs, discussions) is sufficient infrastructure

Concerns:
- Getting domain experts to review agent skills is a novel ask — there is no established norm for "peer review of an AI agent skill"
- External users may have very different compute environments (no Slurm, different module systems, cloud instead of HPC)
- The feedback loop from Ring 2/3 back to skill improvement needs to be structured or it will be ignored

### Position 4: Cross-Skill Domain Architecture First

Perspective: Systems architecture / domain modeling

Position: Before scaling individual skills, define the shared domain layer that all popgen skills will build on: standard data contracts (how a VCF, population list, chromosome table, and phenotype file are represented), shared QC patterns (sample-list validation, chromosome naming, missingness checks), and a common output format that maps to publication artifacts. Individual skills become thin wrappers over this shared foundation.

Assumptions:
- The selection-scan skill already has ~60% of the QC and data handling that genomic-selection also needs
- Without a shared layer, each new skill will re-invent sample-list parsing, chromosome validation, and Slurm submission
- Publication artifacts (Manhattan plots, accuracy tables, methods paragraphs) have common structural patterns across popgen analyses

Concerns:
- Premature abstraction — with only two skills, the "shared layer" might encode the wrong abstractions
- The selection-scan generator is 880 lines of Python; refactoring it into a shared library is a significant Builder task
- The genomic-selection skill operates through R (GenSel4R, rrBLUP) while selection-scan is Python + bash; a shared layer must be language-agnostic or the abstraction breaks

## Agreements

All four positions agree on:

1. **Skills need defined quality levels** — the current binary "exists / doesn't" is insufficient for recommending skills to others.
2. **Testing on more than one dataset is mandatory** before any external recommendation.
3. **Domain expert validation is the gold standard** — automated tests catch bugs, but only a population geneticist can confirm the science is right.
4. **Shared infrastructure between skills is needed** — at minimum, common data contracts for VCF, population lists, and chromosome tables.
5. **Publication readiness is a goal** — skills should be able to generate or contribute to publication-quality figures, tables, and methods text.
6. **The DBTL cycle is the right framework** — greenagent's Designer→Builder→Tester→Learner flow applies to skill development itself.

## Disagreements Resolved

1. **Maturity tiers vs. test breadth** — RESOLVED: Both. Test coverage pyramid is a gate requirement for maturity tier promotion.

2. **When to build the shared domain layer** — RESOLVED: After ~10 tested skills exist. No premature abstraction.

3. **Scope of "publication-quality"** — RESOLVED: Paper-ready outputs first. Framework paper is a future goal.

4. **External user compute environments** — RESOLVED: UNL HCC (Slurm) + local Mac only. No cloud targets now.

5. **Domain expert review format** — RESOLVED: Structured checklist submitted as a GitHub PR.

## Proposed Design Direction

Combine all four positions into a layered architecture with three axes:

### Axis 1: Skill Maturity Ladder (5 tiers)

```
Tier 0: SKETCH    — idea + rough SKILL.md, no code
Tier 1: PROTOTYPE — working code, tested on 1 dataset by developer
Tier 2: VALIDATED — tested on 3+ datasets including toy/benchmark, used by ≥2 lab members
Tier 3: REVIEWED  — domain expert has confirmed scientific validity, external user has run it
Tier 4: PUBLISHED — citable artifact (paper, Zenodo DOI, or versioned release with expert endorsement)
```

Each tier has explicit gate requirements. Promotion is a Learner-proposed, human-approved action tracked in greenagent's promotion-history.

### Axis 2: Test Coverage Pyramid (4 layers)

```
Layer 1: TOY         — simulated data, <1000 markers, runs in <60s, bundled as fixture
Layer 2: BENCHMARK   — known-answer public dataset, runs in <30min locally
Layer 3: PRODUCTION  — real lab data on HCC, full Slurm pipeline, hours
Layer 4: ADVERSARIAL — edge cases: missing data, wrong species, mismatched IDs, empty VCF
```

Maturity tier gates reference test layers:
- Tier 1 (PROTOTYPE) requires Layer 1 passing
- Tier 2 (VALIDATED) requires Layers 1-2 passing, Layer 3 attempted
- Tier 3 (REVIEWED) requires Layers 1-3 passing, Layer 4 documented
- Tier 4 (PUBLISHED) requires all four layers passing with reproducibility evidence

### Axis 3: Adoption Rings (4 rings)

```
Ring 0: DEVELOPER   — skill author, full access, tests on own data
Ring 1: LAB         — lab members install and run, file issues, suggest improvements
Ring 2: COLLABORATOR — trusted external users with different data/species, structured feedback
Ring 3: PUBLIC      — open release with documentation, example data, and expert endorsement
```

Ring progression requires:
- Ring 0→1: README with installation + example, at least one non-author lab member runs it
- Ring 1→2: User guide, example dataset bundled, issue tracker active, at least one different species/dataset
- Ring 2→3: Domain expert sign-off, versioned release, citable reference, compute-environment documentation

### Cross-Skill Domain Layer

Deferred until ~10 skills exist. For now, each skill is self-contained. Document what each skill expects as input/output, but do not extract shared libraries yet. When the time comes:
- **Phase A**: Define data contracts as schemas (VCF input spec, population-list spec, chromosome-table spec) based on patterns observed across 10+ skills.
- **Phase B**: Extract shared validation utilities into `lib/popgen-contracts/`.
- **Phase C**: Build publication-artifact generators as a shared skill pack.

### Skill Development DBTL Integration

Each new skill or skill version goes through a DBTL cycle:
- **Designer**: Writes the skill's one-page design + debate plan
- **Builder**: Implements the skill code, SKILL.md, references, generator scripts
- **Tester**: Runs the test pyramid at the appropriate layers for the target tier
- **Learner**: Extracts reusable patterns, proposes knowledge promotions, updates the shared domain layer

### Repo Structure (Current — No Restructuring)

Keep the current layout. Add maturity and test infrastructure alongside existing skills:

```
POPGEN/
  Selection_scan/
    Claude/run-selection-scan/    # Existing — keep as-is
    Codex/run-selection-scan/     # Existing — keep as-is
    MATURITY.md                   # NEW: tier + gate evidence
    tests/
      toy/                        # NEW: Layer 1 fixtures
      benchmark/                  # NEW: Layer 2 known-answer data
      production/                 # NEW: Layer 3 HCC run records
      adversarial/                # NEW: Layer 4 edge cases
    review/
      checklist-template.md       # NEW: domain expert review checklist
  doc/
  plan/
    design/                       # Designer output
    build/                        # Builder implementation plans
  .greenagent/
    policies/
      skill-maturity.yaml         # NEW: maturity ladder spec
```

Restructuring into a unified `skills/` layout happens after ~10 tested skills exist.

## Builder Handoff Summary

After human approval, this design package hands off to Builder for phased implementation planning. Designer does not prescribe implementation phases; Builder owns that decomposition within the approved scope.

Builder should plan for the following design deliverables:

- Maturity ladder specification as a YAML schema in `.greenagent/policies/skill-maturity.yaml`
- Test pyramid framework with fixture directories alongside existing skills (e.g., `Selection_scan/tests/`)
- Domain expert review checklist template (structured checklist → GitHub PR workflow)
- MATURITY.md template and initial assessment for `selection-scan` (Tier 1, maize-only so far)
- Publication-artifact focus: ensure skills produce paper-ready figures, tables, and methods text
- Dual compute-target support: UNL HCC (Slurm) and local Mac execution
- Adoption ring documentation requirements per ring level
- Skill catalog in README.md with maturity badges

Builder's implementation plan should respect:

- **No repo restructuring** — work within the current `Selection_scan/Claude/` and `Selection_scan/Codex/` layout
- **No shared-library extraction** — each skill stays self-contained until ~10 skills exist
- **Species scope is grasses** — test fixtures should use maize and sorghum data; Tier 2 requires both
- The greenagent DBTL cycle and promotion pipeline governs skill maturity promotions
- Human approval required for every maturity tier promotion
- Skills must remain installable as standalone packages (copy a directory, it works)
- Platform-specific variants (Claude, Codex) stay separate but share test fixtures

## Human Decisions (Resolved 2026-06-26)

1. **Scope of "publication"** — Paper-ready outputs first. The framework paper is a future goal, not the immediate priority. Skills should produce figures, tables, and methods text usable in manuscripts.

2. **Priority skill candidates** — Deferred. Next skills will be determined later. Do not build the shared domain layer prematurely; wait until we have more skills to discover real shared patterns.

3. **Domain expert review format** — Structured checklist + GitHub PR. Build a review checklist template that domain experts fill out, submitted as a PR for traceability.

4. **Compute targets** — Dual-target: UNL HCC (Slurm) and local Mac. No cloud targets for now. Skills must run on both environments.

5. **Species scope** — Grass crops, primarily maize and sorghum. Maturity promotion to Tier 2+ requires testing on at least two grass species. Skills are not expected to generalize beyond grasses at this stage.

6. **Repo restructuring timeline** — Do NOT restructure now. Keep the current `Selection_scan/Claude/` and `Selection_scan/Codex/` layout. Restructure after ~10 tested skills exist. Builder should work within the current structure and focus on building the test pyramid and maturity tracking for existing skills.

## Human Input Still Needed

- None at this time. Design is approved for Builder handoff.

Cross-check reminder: please cross-check this saved plan before any Builder implementation begins. This plan does not authorize implementation, execution, or scope expansion.
