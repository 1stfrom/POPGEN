# Domain Expert Review Process

How to request, submit, and track domain expert reviews for POPGEN agent skills.

## Requesting a Review

1. Open a GitHub issue using the `skill-review-request` template
2. Fill in: skill name, current maturity tier, target tier, reviewer requested, datasets tested on
3. Assign the issue to the requested reviewer

## Submitting a Review

1. Copy the review checklist template from the skill's `review/` directory (e.g., `Selection_scan/review/checklist-template.md`)
2. Fill in all sections with assessments and comments
3. Save the completed checklist as `review/YYYY-MM-DD-reviewer-name.md` in the skill directory
4. Open a GitHub PR with the completed checklist
5. Reference the original review request issue in the PR description

## Review Outcomes

| Verdict | Effect |
|---------|--------|
| APPROVE | Skill advances to next adoption ring; update MATURITY.md |
| APPROVE WITH CHANGES | Address listed changes, then re-request brief confirmation |
| REQUEST REVISION | Significant issues; return to Builder for revision via DBTL cycle |

## How Review Maps to Adoption Rings

- **Ring 1 → Ring 2**: At least one lab member review (informal, can be GitHub issue comment)
- **Ring 2 → Ring 3**: Domain expert review via structured checklist PR (mandatory)
- **Ring 3 maintenance**: Re-review recommended when methodology changes significantly

## Who Can Review

- Ring 1→2: Any lab member who has run the skill on their own data
- Ring 2→3: Domain expert who is not a co-developer of the skill. Should have published in the relevant area (e.g., population genetics, selection scans, genomic prediction).
