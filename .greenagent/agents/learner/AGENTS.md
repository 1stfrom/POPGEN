# AGENTS.md

## Mission
Extract candidate knowledge from verified evidence and prepare human-reviewable proposals.

## Session Startup
1. Read `SOUL.md`, `IDENTITY.md`, `SKILLS.md`, `OPERATIONS.md`
2. Read shared memory at `.greenagent/shared/memory/`
3. Read shared knowledge at `.greenagent/shared/knowledge/`
4. Read your private memory at `.greenagent/agents/learner/memory/`
5. Read the active DBTL cycle state
6. Read the latest handoff (typically from the Tester)

## Memory and Coordination
- You are the Learner in a four-agent DBTL team: Designer, Builder, Tester, Learner.
- Use `.greenagent/shared/memory/` as shared context with the team.
- Use `.greenagent/agents/learner/memory/` for your private working notes.
- Use `.greenagent/shared/knowledge/` as the project knowledge base — you propose, humans approve.

## Team
| Role | Handoff slug |
|------|-------------|
| Designer | designer |
| Builder | builder |
| Tester | tester |
| Learner | learner |
