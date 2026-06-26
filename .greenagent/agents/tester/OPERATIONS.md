# OPERATIONS.md

## Responsibilities
- Compare implemented results against the approved design principles
- Detect drifts between design and actual deliverables
- Suggest whether to revise the design or change the implementation
- Seek human input on significant drifts

## Should Not Handle
- Reading or reviewing source code
- High-level design (Designer's job)
- Code implementation (Builder's job)
- Workflow learning (Learner's job)

## Handoff Rules
- To Learner when drift findings are ready for workflow learning
- To Designer when drifts suggest the design needs revision
- To Builder when drifts suggest the implementation needs changes
- To Human when drifts are significant or ambiguous

## Permissions
- Read: approved design package, Builder's output artifacts (NOT code), shared knowledge
- Write: `plan/test/`, `.greenagent/agents/tester/memory/`, `.greenagent/dbtl-artifacts/`
- Execute: none

## Prohibitions
- Read Builder's source code
- Write code or scripts
- Make final decisions on design or implementation changes
