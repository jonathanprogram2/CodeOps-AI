# Architecture and design decisions

[Back to README](../README.md)

![Architecture diagram](assets/architecture.png)

The system is composed of fourteen exported n8n workflows rather than one privileged AI agent. The stages below are conceptual: a human explicitly starts the engineering, approval and delivery operations.

## Execution and data flow

| Stage | Components | Persisted evidence |
| --- | --- | --- |
| Intake + specialist routing | Orchestrator, Repository Analyst, Implementation Planner, Code Generator | Task, model label, timing, tool summary, candidate JSON |
| Engineering | Control Center, Engineering Pipeline, Test Runner | Test run, fixed acceptance profile, generated and independent results, tested files |
| Repair (conditional) | Debug & Repair | New candidate, parent ID, source run and repair attempt |
| Review | Code Review | Review ID, run ID, static/AI findings, snapshot and model |
| Decision | Control Center, Human Approval | Reviewer label, reason, decision, review/run/candidate IDs |
| Delivery | Control Center, GitHub Delivery | Approved branch, commit SHA, PR number/URL, delivery status |
| Observability | Delivery Recovery, Operations Analytics, Evidence Audit | Reconciled status, history metrics, local audit output |

## Routing and recovery

```mermaid
flowchart TD
    A[Inspect candidate] --> B[Confirm engineering request]
    B --> C[Run generated and independent tests]
    C --> D{Test outcome}
    D -->|Both passed| E[Static and LLM code review]
    D -->|Generated failed, acceptance passed, attempt 0| F[AI repair proposal]
    D -->|Other failure or limit reached| G[Manual investigation]
    F --> A
    E --> H{Human decision}
    H -->|Reject or findings remain| G
    H -->|Approve with matching evidence| I[Confirm separate delivery request]
    I --> J{Existing delivery?}
    J -->|Yes| K[Inspect or reconcile]
    J -->|No| L[Git tree, commit, branch]
    L --> M[Persist branch-created record]
    M --> N[Create PR and verify response]
    N --> O[Persist PR result]
    O --> P[Manual GitHub review / merge outside automation]
```

The loop in the diagram represents manual re-inspection of a proposed candidate, not an autonomous retry. `repair_attempt` is capped for the demonstrated path. The classifier requires the specific acceptance profile and only sends failed generated tests with passed independent acceptance to repair. The review checks run and candidate information; approval and delivery repeat the evidence checks.

## Separation of interfaces

- Chat input drives the Orchestrator. Repository analysis uses the read-only GitHub MCP endpoint with selected tools: `get_file_contents`, `list_commits`, `list_branches`, `search_code`.
- n8n Control Center actions use fixed action strings, numeric string IDs, a Boolean operator review acknowledgment and exact confirmation strings.
- The Test Runner sub-workflow consumes a candidate ID; the HTTP broker authenticates separately and accepts only the fixed two-file schema.
- GitHub Delivery uses REST calls with its own header-auth credential for the explicitly authorized private lab. Verify repo case, privacy, default branch and archived status before writes.
- Task, candidate, run, review, approval and delivery data are kept in n8n Data Tables. The reports read those tables. Neither report creates a GitHub change.

## Test broker

The local Python HTTP server listens on loopback port 8765. Its contract consists of `GET /health` and authenticated `POST /execute`. It limits request size, validates candidate IDs and file names, checks bounded file sizes, then invokes Docker with a fixed image. It does not take arbitrary shell commands or image names from the candidate request.

The two pytest invocations execute in distinct disposable containers. The independent acceptance run stages the solution and uses the trusted acceptance file without including the generated test file. Containers run as UID/GID 65532 with a read-only root filesystem, no network, no Linux capabilities, no-new-privileges, restricted tmpfs mounts, PID/memory/CPU limits, bounded output and timeouts. The lab broker itself still has access to the local Docker client.

The acceptance profile is deliberately specific: whitespace trimming, lowercase conversion and rejection of empty or whitespace-only strings.

## Trust boundaries and limitations

| Boundary | Implemented control | Remaining limitation |
| --- | --- | --- |
| Agent to repository | Selected read-only MCP tools; separate write workflow | Model input and retrieved text can be untrusted; no formal prompt-injection guarantee |
| Candidate to host | Disposable restricted Docker jobs and fixed file contract | Not a hardened adversarial sandbox; a malicious candidate can attempt to interfere with tests or exploit runtime bugs |
| Human decision | Explicit confirmation and evidence comparison | Reviewer label is self-entered; trusted editor access assumed, not independently authenticated |
| Delivery | Private repo allowlist, branch names, snapshot/ID checks, duplicate detection | Check-then-write is not transactional; no protection against concurrent races or out-of-band changes |
| Evidence | Local snapshots and record checks | No cryptographic signatures, tamper-proof storage or remote commit verification by Evidence Audit |
| Merge | No merge operation in delivery workflow | Actual branch protection is not established by these files |
| Recovery | Verify and reconcile a known existing PR | Example is tied to historical delivery 54, PR 1. Generalized recovery is future work. |

Use a private lab, restrictive credentials, trusted local operators and reviewed development code only. For a production system, use authenticated authorization, transactional state, purpose-built sandboxing with independent attestation, policy-enforced GitHub checks and branch protection, tested retries/compensation and centralized observability.

## Why this design matters

Code generation is probabilistic; delivery decisions are explicit policy. The platform demonstrates how those concerns can be separated with independent checks and durable evidence instead of treating a model answer as a build result.
