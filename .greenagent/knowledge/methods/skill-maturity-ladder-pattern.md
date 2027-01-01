# Knowledge Entry: Skill Maturity Ladder Pattern

## Metadata

```yaml
id: kb-2026-06-26-skill-maturity-ladder-pattern
status: approved
scope: project-scoped
evidence_strength: moderate — designed, implemented, tested with zero drift in 1 cycle
proposed_by: learner
approved_by: JY
promoted_from:
  project: POPGEN
  date: 2026-06-26
  source_cycle: popgen-skill-architecture
provenance:
  design: plan/design/2026-06-26-popgen-skill-architecture.md
  build: plan/build/2026-06-26-popgen-skill-architecture-impl.md
  tester_evidence: plan/test/2026-06-26-skill-architecture-drift-report.md
  learner_review: plan/learn/2026-06-26-skill-architecture-cycle-review.md
contradicts: []
```

## Pattern

Research agent skills progress through a 5-tier maturity ladder with test-layer gates and adoption-ring requirements. Each tier has explicit promotion criteria that must be met before advancing.

## Tiers

```
T0: SKETCH    — idea + rough SKILL.md, no working code
T1: PROTOTYPE — working code, tested on 1 dataset by developer
T2: VALIDATED — tested on 3+ datasets including toy/benchmark, ≥2 species, ≥2 users
T3: REVIEWED  — domain expert sign-off via structured checklist PR, external user
T4: PUBLISHED — citable artifact, all 4 test layers pass, reproducibility evidence
```

## Test Layer Gates

Maturity promotion requires passing specific test layers:
- T1 requires Layer 1 (toy) passing
- T2 requires Layers 1-2 (toy + benchmark), Layer 3 (production) attempted
- T3 requires Layers 1-3 passing, Layer 4 (adversarial) documented
- T4 requires all 4 layers passing

## Adoption Rings

```
R0: DEVELOPER    — skill author only
R1: LAB          — lab members with installation guide
R2: COLLABORATOR — external users with user guide + example data
R3: PUBLIC       — domain expert endorsement + citable reference
```

## Key Properties

- Promotion is never automatic — always requires human approval
- Tracked in MATURITY.md per skill and `.greenagent/policies/skill-maturity.yaml`
- Species scope gates (≥2 species for T2) prevent single-dataset overfitting
- Adoption rings are informational labels assessed by humans, not enforced by code

## Evidence

First application: selection-scan skill assessed at T1 PROTOTYPE, R0 DEVELOPER. Maturity spec, MATURITY.md, and template created. Tester verified all gate definitions correct (24/24 checks passed). Zero drift from design.

## When To Use

When creating a new research skill repository or adding quality tracking to an existing one. Copy `doc/MATURITY-TEMPLATE.md` for each new skill and reference `.greenagent/policies/skill-maturity.yaml` for gate requirements.
