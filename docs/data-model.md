# Evidence data model

[Back to README](../README.md)

The supplied workflows refer to six named n8n Data Tables. They are application records managed in n8n, not raw PostgreSQL tables to create manually. The n8n installation itself persists state using PostgreSQL.

## Relationship model

```mermaid
erDiagram
    TASK ||--o{ CANDIDATE : generates
    CANDIDATE ||--o{ CANDIDATE : repair_lineage
    CANDIDATE ||--o{ TEST_RUN : tested_by
    TEST_RUN ||--o{ CODE_REVIEW : reviewed_by
    CODE_REVIEW ||--o{ APPROVAL : decision_history
    APPROVAL ||--o{ DELIVERY : delivery_history
```

These are logical relationships checked by workflow code, **not database-enforced foreign keys or uniqueness constraints**. Current gates intend to block repeated decisions or deliveries; historical data can contain exceptions.

## Create tables

Create the following custom columns in the n8n UI. Use String, Number and Date/DateTime as available in your version. Do not create n8n's built-in internal `id`, `createdAt` or `updatedAt` columns manually. The domain identifiers below are strings derived from execution IDs; internal row IDs are distinct.

| Table | String columns | Number columns | Date/DateTime columns |
| --- | --- | --- | --- |
| `codeops_tasks` | task_id, request, status, model, received_at, finished_at, tools_used, result, error | duration_ms, specialist_calls | — |
| `codeops_candidates` | candidate_id, task_id, summary, files_json, status, created_at, parent_candidate_id, source_run_id | repair_attempt | — |
| `codeops_test_runs` | run_id, candidate_id, status, generated_tests, acceptance_tests, acceptance_profile, **tested_files_json** | — | created_at |
| `codeops_reviews` | review_id, candidate_id, run_id, review_status, summary, static_findings, ai_findings, reviewed_files_json, model | — | created_at |
| `codeops_approvals` | approval_id, review_id, candidate_id, run_id, decision, reviewer, reason, target_owner, target_repo, target_branch, reviewed_files_json | — | created_at |
| `codeops_deliveries` | delivery_id, approval_id, candidate_id, review_id, run_id, repository, branch, commit_sha, pull_request_url, status | pull_request_number | created_at |

**Important:** `tested_files_json` is produced by Build Test Result and required by review, approval and delivery verification, even though the exported Store Test Result node has an older cached column schema. Create it and refresh that node's table selection and auto-mapping, or explicitly map it to the incoming field. Confirm a saved test row actually contains the complete string before continuing. Likewise refresh all auto-mapped nodes and ensure the repair lineage columns exist. Fresh candidates can have null parent/source run and repair attempt.

JSON-shaped values such as `files_json`, `tested_files_json`, `reviewed_files_json`, `generated_tests`, `acceptance_tests` and the findings are stored as **strings**. Do not reformat snapshots in storage: the workflow compares exact serialized strings.

## State model

| Record | Example state / values |
| --- | --- |
| Task | running, response_generated, failed |
| Candidate | schema_validated (structure validated, not proof of correctness) |
| Test | passed, failed, timeout, runner_error |
| Review | human_review_required, requires_investigation, changes_requested |
| Approval | approved, rejected |
| Delivery | branch_created, pr_created, draft_pr_created |

Keep original evidence rows; repair should create a new candidate with a parent link instead of rewriting tested code.

The screenshots and reports are historical files, not actual n8n Data Table exports. Start with empty tables in a fresh environment and generate fresh IDs. Do not create synthetic rows to bypass the gates.
