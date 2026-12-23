<div align="center">
  <img src="docs/assets/hero.gif" alt="CodeOps AI — governed AI software delivery. Animated illustration of the analyze, generate, test, review and deliver phases." width="100%">

  **An AI-powered engineering automation platform that turns a development request into a tested, reviewed, human-approved GitHub pull request.**

  <p>
    <img alt="n8n 3.6.8" src="https://img.shields.io/badge/n8n-3.6.8-EA4B71?style=flat-square&logo=n8n&logoColor=white">
    <img alt="Ollama Qwen3 8B" src="https://img.shields.io/badge/Ollama-Qwen3%3A8B-252525?style=flat-square">
    <img alt="Python 3.12" src="https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white">
    <img alt="Docker" src="https://img.shields.io/badge/Docker-Sandbox-2496ED?style=flat-square&logo=docker&logoColor=white">
    <img alt="PostgreSQL 17" src="https://img.shields.io/badge/PostgreSQL-17-4169E1?style=flat-square&logo=postgresql&logoColor=white">
    <img alt="GitHub MCP" src="https://img.shields.io/badge/GitHub-MCP%20%2B%20REST-181717?style=flat-square&logo=github&logoColor=white">
  </p>

  [Architecture](#architecture) · [Engineering lifecycle](#engineering-lifecycle) · [Results](#measured-results) · [Screenshots](#project-showcase) · [Setup](#getting-started)

  <sub>Local-first engineering lab • Human-in-the-loop automation • Reproducible evidence • December 2026</sub><br>
  <sub><a href="docs/assets/hero.png">Static cover</a></sub>
</div>

---

## Overview

**CodeOps AI** is a working, modular proof of concept for AI-assisted software engineering and controlled code delivery. It orchestrates specialist AI workflows using n8n, runs inference locally with Ollama, retrieves repository context through the Model Context Protocol (MCP), and uses a custom Python test broker to validate generated Python candidates in disposable Docker containers.

The goal is not simply to generate source code. It is to **connect code generation to the engineering lifecycle**, preserve evidence at each stage, and keep repository writes behind explicit human decisions.

Instead of giving a single AI agent unrestricted repository access, the platform separates read-only analysis, implementation planning, generation, testing, repair proposals, code review, approval and delivery. GitHub changes are proposed in an approval-specific branch and pull request; the automation does not merge them.

| Engineering problem | CodeOps AI approach |
| --- | --- |
| AI-generated code may be incorrect | Separate generated and independent acceptance test suites |
| Agents should not have unrestricted write access | Read-only MCP repository tools; separate GitHub delivery workflow |
| Code can change between testing and approval | ID verification and exact stored file-snapshot comparisons |
| Failed tests need a controlled response | Outcome classification, bounded repair proposals and operator review |
| Delivery can fail after remote creation | Persist branch evidence and reconcile an existing PR |
| Automation needs operational visibility | Six linked data tables, history inspection, metrics and audit regressions |

> **Scope:** This is a local engineering lab, demonstrated with a constrained Python exercise (`normalize_model_name`). It is not a general-purpose autonomous coding service, hardened sandbox or production-ready security boundary.

## Architecture

<p align="center">
  <img src="docs/assets/architecture.png" alt="Conceptual architecture: generation, engineering and governance, delivery, and evidence operations." width="100%">
</p>

The diagram shows the logical lifecycle, not a single continuously executing workflow. The Orchestrator calls specialist tools as needed; the Control Center exposes separate, manually confirmed operations. Tests, approvals and delivery records remain distinct.

### Core design

- **Agent layer** — task intake, read-only GitHub MCP tools, implementation planning and structured code generation.
- **Engineering layer** — candidate retrieval, test execution, decision routing, bounded repair and AI-assisted review.
- **Governance layer** — operator-driven review and delivery commands, evidence verification and approval records.
- **Delivery layer** — GitHub REST operations for an isolated candidate branch and pull request, plus targeted recovery.
- **Evidence layer** — linked data tables backed by the local PostgreSQL-powered n8n instance, operational reporting and local consistency audits.

See the [architecture and control design](docs/architecture.md) and [data model](docs/data-model.md) for the details.

### Technology stack

| Technology | Role |
| --- | --- |
| **n8n** (3.6.8 in supplied Compose) | Workflow orchestration, AI agent nodes, routing, sub-workflows, state and operations |
| **Ollama · Qwen3:8B** | Local generation, planning, repair and code-review inference |
| **Model Context Protocol (MCP)** | Read-only repository context through GitHub MCP |
| **Python 3.12 · pytest 8.3.5** | HTTP test broker, container execution and independent acceptance tests |
| **Docker / Docker Compose** | Local n8n/PostgreSQL infrastructure and disposable test containers |
| **PostgreSQL 17** | Persistent storage for the n8n installation |
| **GitHub REST API** | Repository checks, git tree, commit, branch, standard/draft PR and reconciliation |
| **JavaScript / JSON** | n8n policy checks, expressions, structured records and workflow exports |

## Engineering lifecycle

### 1. Understand and generate

The Orchestrator validates the chat request, records a task, and delegates to specialized AI workflows. Repository Analyst exposes selected read-only MCP tools for files, branches, commits and code search. For explicit /generate requests, the planner helps define implementation requirements; the generator emits a structured candidate containing only the lab's required files. Candidate records are stored separately from task records.

### 2. Test independently

An operator inspects the candidate before starting the Engineering Pipeline. The Test Runner sends reviewed code to a local Python broker. Two separate disposable containers execute:

- **Generated tests:** the tests delivered with the candidate.
- **Independent acceptance tests:** seven fixed checks covering normalization and invalid input, with the generated test file excluded.

The runner records status, exit codes, bounded output, acceptance profile and the exact tested candidate snapshot. Both suites must report success before the pipeline routes to code review.

### 3. Repair selectively

If the generated tests fail but the independent suite passes and no repair has been attempted, Debug & Repair can propose a new candidate, preserving lineage and the source test run. The proposal requires another human inspection before execution. Other failures, timeouts, infrastructure errors or an exhausted repair attempt require manual investigation.

### 4. Review and approve

The Code Review workflow performs heuristic static screening and schema-constrained AI review. A candidate that passes the review gate still requires a human decision. The Human Approval workflow checks the test and review records, matching file snapshots, findings and explicit confirmation. Approval or rejection is stored with a reason and reviewer label.

### 5. Deliver deliberately

Delivery is a separate confirmed operation. The workflow validates the approved evidence chain, blocks an existing candidate or approval delivery, checks the private lab repository and writes the two allowed files under an isolated candidate-specific path. It creates a git tree, commit, branch and PR, verifies returned metadata, and saves the delivery result.

**No automatic merge.** If a PR exists but the local delivery record was not finalized, the included recovery example shows how to verify the existing PR and update the pending record rather than creating another PR.

### Operator commands

The Control Center uses structured fields, not open-ended agent commands. Substitute IDs from your own records.

| Action | Required fields | Confirmation |
| --- | --- | --- |
| `inspect_candidate` | `candidate_id` | None |
| `run_engineering` | `candidate_id`, `reviewed=true` after inspection | `RUN ENGINEERING <candidate_id>` |
| `record_review_decision` | `review_id`, `decision=approve/reject`, `reviewer`, `reason` | `APPROVE REVIEW <review_id>` or `REJECT REVIEW <review_id>` |
| `deliver_approved` | `approval_id`, `pr_mode=standard/draft` | `DELIVER APPROVAL <approval_id> AS STANDARD PR` or `... AS DRAFT PR` |

These confirmations are application-level safeguards for a trusted local operator, not independent authentication or access control.

## Measured results

<p align="center">
  <img src="docs/assets/outcomes.png" alt="Lab results: 9 of 12 test runs passed; acceptance passed in 11 of 12; 3 of 3 delivery records verified; 7 of 7 audit regression scenarios passed." width="100%">
</p>

The exported [operations report](evidence/operations-report.json) and [evidence audit](evidence/evidence-audit.json) document actual local development history, including failures and retries, captured December 22, 2026.

| Metric | Observed result |
| --- | ---: |
| Configured workflows / nodes | **14 / 155** |
| Recorded tasks / candidates | 3 / 6 |
| Repair candidate records | 4 |
| Overall test pass rate | 9/12 (75%) |
| Independent acceptance pass rate | 11/12 (91.67%) |
| Historical test outcomes | 9 passed, 2 failed, 1 runner error |
| Code reviews | 5 |
| Human decisions | 4 approved, 1 rejected |
| GitHub pull requests created | **3** |
| Delivered records verified by local evidence audit | **3/3** |
| Pending reconciliation at report time | 0 |
| Negative audit regression scenarios | **7/7** |
| Mean / P95 recorded task duration | 94.326 s / 146.841 s (3 samples) |

The 7 audit regressions simulate unapproved delivery, failed acceptance, review findings, changed code, mismatched run, wrong repository and invalid commit SHA using mutated copies of the evidence. They validate the audit logic; they are not seven live attacks or a claim of production security. The report also identifies one historical review with two decisions, which is retained rather than removed from the evidence. Current approval workflow includes a duplicate-decision check.

These measurements describe a small lab dataset, **not** universal coding accuracy, a performance guarantee or a production service-level agreement. See [validation and evidence](docs/validation.md).

### End-to-end trace

One successful candidate offers a concrete, joinable audit trail:

| Record | Identifier | Role |
| --- | --- | --- |
| Task | 86 | Development request |
| Candidate | 87 | Generated implementation |
| Test run | 90 | 4 generated tests + 7 acceptance tests passed |
| Code review | 91 | Automated review, human review required |
| Human approval | 93 | Approved evidence |
| Delivery | 95 | Verified delivery record |
| GitHub PR | #3 | Open PR targeting `main` |

The screenshots and evidence exports preserve this relationship. PR #3 was open at capture; the lab does not claim it was merged.

## Project showcase

### Control Center — explicit engineering operations

<a href="screenshots/04-control-center.png"><img src="screenshots/04-control-center.png" alt="Control Center branches for engineering, inspection, review decisions and GitHub delivery" width="100%"></a>

The Control Center is the operator-facing dispatcher, routing validated requests to separate sub-workflows without handing write permission to the AI agent.

### Sandbox testing — two evidence streams

<a href="screenshots/06-sandbox-testing.png"><img src="screenshots/06-sandbox-testing.png" alt="Successful test run 90 for candidate 87; generated and independent acceptance tests both passed" width="100%"></a>

Test run 90 recorded four passing generated tests and seven passing independent acceptance tests. This is evidence from an actual lab workflow execution, not a mock UI.

### Human approval — controlled handoff

<a href="screenshots/08-human-approval.png"><img src="screenshots/08-human-approval.png" alt="Successful human-approval execution in n8n" width="100%"></a>

The approval workflow links the code review, test run and candidate to a recorded decision before delivery can be requested.

### GitHub delivery — a real pull request

<a href="screenshots/09-github-pull-request.png"><img src="screenshots/09-github-pull-request.png" alt="GitHub pull request 3 for approved candidate 87, including test run 90, code review 91 and approval 93" width="100%"></a>

The PR includes traceable evidence identifiers and remains open for manual review and merge. The actual demonstration repository is private; screenshots document the observed result.

<details>
<summary><strong>Explore the complete 12-image execution gallery</strong></summary>

| Screenshot | What it demonstrates |
| --- | --- |
| [Workflow inventory](screenshots/01-workflow-overview.png) | All 14 n8n workflows |
| [Orchestrator](screenshots/02-orchestrator.png) | AI specialist delegation |
| [Engineering Pipeline](screenshots/03-engineering-pipeline.png) | Test, repair and review routing |
| [Control Center](screenshots/04-control-center.png) | Operator action routing |
| [GitHub Delivery](screenshots/05-github-delivery.png) | Evidence checks and GitHub operations |
| [Sandbox testing](screenshots/06-sandbox-testing.png) | Passing independent and generated tests |
| [AI repair](screenshots/07-ai-repair.png) | Repair proposal and candidate lineage |
| [Human approval](screenshots/08-human-approval.png) | Recorded review decision |
| [GitHub PR](screenshots/09-github-pull-request.png) | Evidence-linked PR #3 |
| [All GitHub PRs](screenshots/09b-github-delivery-overview.png) | Three separate delivered candidates |
| [Operations Analytics](screenshots/10-operations-analytics.png) | Consolidated historical metrics |
| [Evidence Audit](screenshots/11-evidence-audit.png) | Stored evidence and regression outcomes |

</details>

## Workflow inventory

Each linked file is an exported workflow definition. Node counts include trigger, model, parser and tool nodes.

| Workflow | Nodes | Responsibility |
| --- | ---: | --- |
| [Orchestrator](workflows/CodeOps%20AI%20-%20Orchestrator.json) | 14 | Task intake, agent delegation and task records |
| [Repository Analyst](workflows/CodeOps%20AI%20-%20Repository%20Analyst.json) | 4 | Read-only GitHub MCP context |
| [Implementation Planner](workflows/CodeOps%20AI%20-%20Implementation%20Planner.json) | 3 | Implementation plan |
| [Code Generator](workflows/CodeOps%20AI%20-%20Code%20Generator.json) | 8 | Structured candidate generation |
| [Test Runner](workflows/CodeOps%20AI%20-%20Test%20Runner.json) | 10 | Invoke broker and record test evidence |
| [Debug & Repair](workflows/CodeOps%20AI%20-%20Debug%20%26%20Repair.json) | 12 | Bounded repair proposals |
| [Engineering Pipeline](workflows/CodeOps%20AI%20-%20Engineering%20Pipeline.json) | 13 | Test outcome classification and review routing |
| [Code Review](workflows/CodeOps%20AI%20-%20Code%20Review.json) | 14 | Static screening and structured AI review |
| [Human Approval](workflows/CodeOps%20AI%20-%20Human%20Approval.json) | 14 | Evidence-bound human decisions |
| [GitHub Delivery](workflows/CodeOps%20AI%20-%20GitHub%20Delivery.json) | 25 | Verified branch and PR creation |
| [Delivery Recovery](workflows/CodeOps%20AI%20-%20Delivery%20Recovery.json) | 5 | Reconcile a known pending delivery |
| [Control Center](workflows/CodeOps%20AI%20-%20Control%20Center.json) | 16 | Run, inspect, approve and deliver actions |
| [Operations Analytics](workflows/CodeOps%20AI%20-%20Operations%20Analytics.json) | 9 | Historical metrics and data quality |
| [Evidence Audit](workflows/CodeOps%20AI%20-%20Evidence%20Audit.json) | 8 | Evidence verification and negative regressions |
| **Total** | **155** | |

## Safety, reliability and governance

CodeOps AI demonstrates a defense-in-depth design **within a trusted single-operator lab**:

- Read-only MCP endpoint and selected tools; separate scoped GitHub delivery credentials.
- Explicit confirmations and manual review before candidate execution, approval and delivery.
- Fixed candidate file allowlist, request-size limits, authentication and input checks at the test broker.
- Disposable non-root containers with no network, read-only root filesystem, temporary working directories, bounded resources and no host filesystem or Docker socket mount into test jobs.
- Independent acceptance profile and stored snapshots; no delivery with unresolved findings.
- Repository, branch, commit and evidence validation; duplicate delivery checks and targeted recovery.
- No programmatic merge, production deployment or claim of adversarial isolation.

Important limitations include the narrow acceptance contract, non-exhaustive static/LLM review, self-entered reviewer identity, non-atomic duplicate checks, local evidence that is not cryptographically signed, and a recovery workflow customized to one historical incident. Standard Docker containers are not a hardened execution environment for unknown hostile code. The full [architecture notes](docs/architecture.md#trust-boundaries-and-limitations) explain what would need to change for enterprise deployment.

## Getting started

This repository is a portfolio and reconstruction package, **not a one-command deployment**: credentials, the six table schemas and imported workflow IDs must be configured on a fresh n8n instance. The exports retain original lab references and sample IDs, intentionally preserving the demonstrated implementation. Use a new private sandbox repository and do not run deliveries against a production repo.

1. Install Docker Desktop, Python and Ollama on a trusted local development machine.
2. Configure `infrastructure/.env` using the included example; start n8n and PostgreSQL with Compose.
3. Build the runner image and start the local authenticated broker.
4. Create the six n8n Data Tables, import the 14 workflows and reconnect references.
5. Bind credentials, adjust the explicit repository allowlist for your **own** private lab and verify local connectivity.
6. Test generation, inspect the candidate, run both suites, review and approve; only then test PR delivery.

**[Full step-by-step setup guide →](docs/setup.md)**  
[Data table schemas](docs/data-model.md) · [Runner guide](runner/README.md) · [Validation guide](docs/validation.md)

## Repository structure

```text
CodeOps-AI/
├── README.md
├── .gitignore
├── docs/
│   ├── assets/               # Animated cover, architecture and outcomes
│   ├── architecture.md       # System design, flow and trust boundaries
│   ├── data-model.md         # Six linked n8n data tables
│   ├── setup.md              # Local reconstruction and credential setup
│   ├── validation.md         # Recorded results and test protocols
│   └── portfolio-kit.md      # Resume, interview and demo talking points
├── evidence/                 # Historical operations + audit JSON
├── infrastructure/
│   ├── docker-compose.yml    # n8n + PostgreSQL
│   └── .env.example          # Placeholder configuration; no secrets
├── runner/                   # Python broker, sandbox image, tests
├── screenshots/              # Actual project execution evidence
└── workflows/                # 14 n8n workflow JSONs
```

## Future development

- Parameterize repository bindings and generalize recovery using verified persisted records.
- Add additional independent acceptance profiles, isolated worker infrastructure and adversarial testing.
- Replace manual reviewer strings with authenticated identities and role-based authorization.
- Introduce transactional ownership/uniqueness controls and robust delivery reconciliation.
- Add CI verification, branch protection, structured tracing and broader evaluation datasets.

## Author

**Jonathan Mirabal** · AI Engineering & Automation

Built as a hands-on systems engineering portfolio project exploring AI orchestration, MCP, local LLMs, reproducible testing, human-in-the-loop decisions and controlled software delivery.

[GitHub profile](https://github.com/jonathanprogram2)

<div align="center">
  <sub>Built to make AI-assisted engineering more verifiable, traceable and human-controlled.</sub>
</div>
