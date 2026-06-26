# Pattern Notes

Cross-cycle patterns and recurring findings worth tracking.

<!-- Add entries as: ## YYYY-MM-DD - pattern observation -->

## 2026-06-26 — Inline human review is faster than formal cycle-chat

Human answered 6 design questions as inline bullets directly in the debate plan file. Designer revised in-place. No separate review artifact needed. Watch whether this holds for more complex designs or if formal cycle-chat is needed when disagreements arise.

## 2026-06-26 — Builder writes docs before artifacts exist, Tester catches staleness

MATURITY.md Phase 1 said "Toy: Not built" but Phase 2 built the toy tests. Tester caught it. Same pattern observed in prior greenagent cycles. Mitigation: Builder should update cross-phase docs as a Phase 5/close-out step, or Tester should check for doc-artifact sync as standard.

## 2026-06-26 — plan/ directory convention scales to 4 DBTL roles cleanly

`plan/design/`, `plan/build/`, `plan/test/`, `plan/learn/` with `YYYY-MM-DD-title.md` naming — no confusion, no collisions, each role's output clearly separated. First evidence that this works; confirm in next cycle.
