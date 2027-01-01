# Knowledge Entry: Domain Expert Review Checklist Pattern

## Metadata

```yaml
id: kb-2026-06-26-domain-expert-review-checklist-pattern
status: approved
scope: project-scoped
evidence_strength: moderate — checklist created and validated by Tester (19/19 checks), not yet used by an actual domain expert
proposed_by: learner
approved_by: JY
promoted_from:
  project: POPGEN
  date: 2026-06-26
  source_cycle: popgen-skill-architecture
provenance:
  implementation: Selection_scan/review/checklist-template.md
  process_doc: doc/REVIEW_PROCESS.md
  issue_template: .github/ISSUE_TEMPLATE/skill-review-request.md
  tester_evidence: plan/test/2026-06-26-skill-architecture-drift-report.md (T5)
  learner_review: plan/learn/2026-06-26-skill-architecture-cycle-review.md
contradicts: []
```

## Pattern

Domain expert review of research agent skills uses a structured checklist submitted as a GitHub PR. The checklist has 7 standard sections with yes/no checkboxes and free-text notes, plus 3 verdict options.

## Checklist Sections

1. **Scientific Validity** — are the statistical methods appropriate?
2. **Statistical Methods and Parameters** — are defaults well-justified?
3. **Parameter Defaults** — are quality filters and resource settings reasonable?
4. **Output Interpretation** — do outputs support methods-section reporting?
5. **Species Applicability** — does the skill generalize across target species?
6. **Edge Cases and Robustness** — are failure modes detected and reported?
7. **Reproducibility** — are parameters recorded and outputs preserved?

## Verdict Options

- **APPROVE** — skill is scientifically valid, advance to next adoption ring
- **APPROVE WITH CHANGES** — valid with minor corrections, re-confirm after fixes
- **REQUEST REVISION** — significant issues, return to Builder via DBTL cycle

## Workflow

1. Skill author opens GitHub issue using `skill-review-request` template
2. Reviewer copies checklist template from `{skill}/review/checklist-template.md`
3. Reviewer fills in all sections, saves as `{skill}/review/YYYY-MM-DD-reviewer-name.md`
4. Reviewer opens GitHub PR with completed checklist
5. Review outcome maps to adoption ring progression (R1→R2 or R2→R3)

## Key Properties

- Reviewer does not need to run the skill — reviews outputs and methodology
- Checklist is completable by reading SKILL.md, pipeline notes, and sample outputs
- Reviewer identification fields provide traceability (name, affiliation, expertise, date)
- Each skill creates its own domain-specific checklist adapting the 7-section structure
- Review artifacts are stored in the skill's `review/` directory, versioned in git

## Evidence

Selection-scan checklist: 33 checkboxes across 7 sections. Tester validated completeness against typical population-genetics paper requirements (19/19 PASS, 1 WARN for MAF — subsequently fixed).

## Limitations

- Not yet tested with an actual domain expert reviewer
- Checklist content is domain-specific (popgen/selection-scan); other domains need adapted questions
- The 7-section structure is generalizable; the checkbox content is not

## When To Use

When a research skill reaches adoption Ring 1 (LAB) and is preparing for Ring 2 (COLLABORATOR) or Ring 3 (PUBLIC). Create a domain-specific checklist by adapting the 7 standard sections to the skill's analytical methods.
