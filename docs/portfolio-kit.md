# Portfolio presentation kit

[Back to README](../README.md)

## Resume project entry

**CodeOps AI — AI Engineering Automation Platform**  
n8n · Ollama/Qwen3 · MCP · Python · Docker · PostgreSQL · GitHub REST API

- Designed and implemented a modular AI-assisted software engineering platform with 14 n8n workflows and 155 configured nodes, combining local LLM orchestration, read-only GitHub MCP, isolated Python testing, bounded repair and human approval gates.
- Built evidence-linked GitHub delivery and recovery workflows; demonstrated 3 pull requests, verified 3/3 delivery records in a local audit, and passed 7/7 negative audit regression scenarios on a constrained Python lab.

Use these metrics as local lab results, not production throughput or claims of a guaranteed security boundary.

## Short interview introduction

"I built CodeOps AI because I wanted to go beyond generating code with an AI model. I designed a modular engineering pipeline that can plan, generate and test Python candidates, route failures to a bounded repair workflow, and require human approval before a separate delivery workflow creates a GitHub pull request. The system keeps the whole evidence chain traceable, and I built reporting and recovery workflows to understand what happens when the automation fails."

## Two-minute demo outline

1. **0:00–0:20:** Open the workflow inventory and explain the problem: AI-generated code needs tests, approvals and delivery policy.
2. **0:20–0:45:** Show the Orchestrator, specialist tools and read-only MCP.
3. **0:45–1:05:** Show real test evidence (candidate 87, run 90), separate independent and generated suites, and the conditional repair path.
4. **1:05–1:25:** Explain why approval does not automatically deliver. Show Control Center confirmation fields and approval evidence.
5. **1:25–1:45:** Open PR #3 and highlight the linked evidence IDs, isolated files and manual merge.
6. **1:45–2:00:** Show operations metrics, 3/3 audited records and 7/7 fixture regressions; note that this is a constrained lab and describe next production steps.

Do not show secrets, private source beyond what is approved for a demo, or unreviewed workflow settings on camera.

## Interview discussion themes

- Why use a read-only agent and a separate privileged delivery boundary?
- Why run a candidate-generated test suite and an independently controlled acceptance suite?
- How do you detect stale or mismatched evidence?
- Why concentrate on recovery, approval blocking and failure paths instead of only a happy path?
- How would you generalize the narrow lab profile, strengthen operator identity, and handle concurrent deliveries?

These are natural AI automation and solutions-engineering tradeoffs to explain in an interview.
