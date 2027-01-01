# Drift Report: POPGEN Skill Architecture Implementation

Date: 2026-06-26
Primary role: Tester
Design: `plan/design/2026-06-26-popgen-skill-architecture.md`
Implementation: `plan/build/2026-06-26-popgen-skill-architecture-impl.md`
Status: implementation verified

## Test Summary

| Test | Result | Detail |
|------|--------|--------|
| T1: Deliverables exist | 20/20 PASS | All files from all 6 phases present |
| T2: Maturity spec validation | 24/24 PASS | 5 tiers, 4 rings, correct gates (grep false-negative confirmed as counting artifact) |
| T3: MATURITY.md accuracy | 9/9 PASS, 1 WARN | Tier T1 honest, sorghum not-tested, all promotion boxes unchecked |
| T4: Toy tests (clean run) | 9/9 PASS | Fixtures regenerated from scratch, all tests pass on Mac |
| T5: Review checklist | 19/19 PASS, 1 WARN | 7 sections, 32 checkboxes, 3 verdict options, all key concepts covered |
| T6: Adoption ring honesty | 6/6 PASS | R0 DEVELOPER for selection-scan, T0 SKETCH for genomic-selection, gaps documented |
| T7: Design-implementation drift | 10/10 PASS, 0 DRIFT | No restructuring, no shared lib, species scope correct, generator untouched |

## Overall Verdict

**No significant drift detected.** The Builder's implementation faithfully follows the approved design and the human's 6 decisions.

## Minor Findings (Not Drift)

### 1. MAF not in review checklist (T5 warning)

The domain expert review checklist covers XP-CLR, Fst, ANGSD, LD, window sizes, SNPs, and chromosomes but does not explicitly ask the reviewer to evaluate MAF filtering thresholds. MAF is covered in the PLINK workflow but not called out as a review question.

**Severity**: Cosmetic
**Recommendation**: Add one checkbox under "Statistical Methods" asking whether the MAF threshold is appropriate for the study design. This is a Builder fix, not a design revision.

### 2. MATURITY.md says "Toy: Not built" but toy tests now pass (T3 note)

The MATURITY.md was written before the toy test framework was built in Phase 2. It correctly says "Not built" as of initial assessment, but the toy tests now pass 9/9. The MATURITY.md should be updated to reflect that the toy layer is now operational.

**Severity**: Cosmetic — stale documentation, not a drift from design
**Recommendation**: Builder updates MATURITY.md toy row to "Built — 9/9 passing" after this Tester report is reviewed.

### 3. Toy fixture size well within budget

Toy fixtures are 72 KB total (limit was <1 MB). No concerns about git bloat.

## Design Constraints Verified

| Constraint | Verified |
|-----------|----------|
| No repo restructuring | Yes — Selection_scan/Claude/ and Codex/ untouched |
| No shared-library extraction | Yes — no lib/ directory created |
| Species scope: grasses (maize, sorghum) | Yes — in maturity spec and MATURITY.md |
| Compute targets: HCC + Mac | Yes — in maturity spec, toy tests run on Mac |
| Structured checklist + GitHub PR | Yes — checklist template + issue template created |
| Paper-ready outputs first | Yes — publication checklist maps outputs to paper sections |
| Human approval for tier promotion | Yes — maturity spec requires human approver |
| Skills installable as standalone packages | Yes — no changes to existing skill directories |
| No existing code modified | Yes — only README.md edited; generator script untouched |

## Learner Handoff

Findings ready for Learner review:

1. **Toy test pattern is reusable** — the generate-fixtures → run-generator → verify-outputs pattern can be templated for future skills.
2. **Review checklist structure is generalizable** — 7 sections + 3 verdicts can become a greenagent template.
3. **MATURITY.md + maturity YAML is a promotable pattern** — could become a greenagent knowledge entry for skill lifecycle management.
4. **Minor fix needed**: Add MAF checkbox to review checklist and update MATURITY.md toy status.
