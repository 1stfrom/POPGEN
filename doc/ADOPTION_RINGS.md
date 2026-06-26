# Adoption Rings

Documentation and readiness requirements for each ring of skill adoption.

## Ring 0: DEVELOPER

The skill author has built and run the skill on their own data.

**Minimum requirements:**
- Working SKILL.md with description and usage instructions
- At least one successful run by the author
- Code committed to the POPGEN repo

**Documentation:** SKILL.md only.

## Ring 1: LAB

Lab members can install and run the skill independently.

**Requirements:**
- README with installation instructions for both Claude Code and Codex
- Example command showing a complete invocation
- Expected output sample so users can verify their run worked
- At least one non-author lab member has installed and run the skill
- GitHub issues enabled for bug reports

**Documentation:** SKILL.md + installation section in README + example output.

**Feedback mechanism:** GitHub issues. Lab members report bugs, confusing parameters, or missing documentation.

## Ring 2: COLLABORATOR

Trusted external users with different data or species can run the skill.

**Requirements:**
- User guide covering all parameters and common workflows
- Bundled example dataset (small enough to commit, or download script)
- GitHub issue tracker actively monitored
- Tested on at least 2 grass species (e.g., maize and sorghum)
- At least one external user has run the skill and provided structured feedback
- Compute-environment notes for both UNL HCC (Slurm) and local Mac

**Documentation:** User guide + example dataset + compute-environment docs.

**Feedback mechanism:** GitHub issues + structured feedback form or checklist.

## Ring 3: PUBLIC

Open release with domain expert endorsement and citable reference.

**Requirements:**
- Domain expert sign-off via structured review checklist submitted as GitHub PR
- Versioned GitHub release with semantic versioning
- Citable reference: DOI (Zenodo), preprint, or published paper
- Compute-environment documentation for HCC and Mac
- All four test layers documented (toy, benchmark, production, adversarial)

**Documentation:** Full user guide + API/parameter reference + publication checklist + review checklist.

**Feedback mechanism:** GitHub issues + discussions. Review requests via issue template.

## Current Skill Assessments

| Skill | Ring | Gap to Next Ring |
|-------|------|-----------------|
| selection-scan | R0: DEVELOPER | Needs non-author lab member run, example output sample |
| genomic-selection | R0: DEVELOPER | greenagent global skill, not yet in POPGEN repo test framework |
