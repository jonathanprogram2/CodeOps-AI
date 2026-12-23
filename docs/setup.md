# Local reconstruction guide

[Back to README](../README.md)

This guide explains how to reconstruct the demonstrated Windows/Docker Desktop lab using its exported workflows. It is **not a turnkey deployment**. The exports contain original instance-specific node and table references, manual sample IDs, repository settings and no credential bindings. The live database and original credential values are intentionally absent.

Do not run this on a production repo or with unknown hostile code. Use a private disposable repo with initial `main` commit and a clear lab boundary. Read [trust boundaries](architecture.md#trust-boundaries-and-limitations).

## 1. Prerequisites

- Windows PowerShell, Docker Desktop with Linux containers, Python, and Ollama on the local host.
- Sufficient local resources for Qwen3:8B.
- GitHub account and private demonstration repository with `main` as default branch.
- The original compose uses n8n 3.6.8 and PostgreSQL 17; availability/compatibility of these specific tags needs verification in your environment.

From the repository root:

```powershell
Set-Location .\infrastructure
Copy-Item .env.example .env
notepad .env
```

Replace both placeholders with independent high-entropy secrets before continuing. Back up the encryption key privately; losing/changing it can make existing encrypted credentials unusable. Do not overwrite an existing installation's encryption key.

```powershell
docker compose up -d
docker compose ps
```

Open the local n8n editor at `http://localhost:5678` and complete initial account setup. The provided Compose binds the editor to loopback. Keep it local and do not open public tunnels.

Start Ollama separately, pull the model with `ollama pull qwen3:8b`, and verify that it can serve the model locally. The model is not bundled in the archive.

## 2. Test broker and model connectivity

Open PowerShell at the repository root in a separate terminal:

```powershell
Set-Location .\runner
python -m unittest test_broker -v
docker build -t codeops-sandbox:0.1 .
$env:CODEOPS_RUNNER_TOKEN = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
python runner_server.py
```

The runner token is an independent local credential, not your GitHub token. Keep the terminal open. Use the same secret in the n8n runner credential, without committing or exposing it. Close the broker when the lab is not in use.

In another terminal, from the repository root:

```powershell
Invoke-RestMethod http://localhost:8765/health
Set-Location .\infrastructure
docker compose exec n8n node -e "fetch('http://host.docker.internal:8765/health').then(r=>r.text()).then(console.log).catch(console.error)"
docker compose exec n8n node -e "fetch('http://host.docker.internal:11434/api/tags').then(r=>r.text()).then(console.log).catch(console.error)"
```

Use the returned health/model responses to validate connectivity. If either host service is unreachable from the n8n container, stop and diagnose Docker Desktop/host networking. Do not bypass the failure by exposing the test broker to the LAN or public internet. See [runner notes](../runner/README.md).

## 3. Credentials

Create credentials in n8n's credential manager, selecting them in the imported nodes. Do not paste actual tokens into workflow parameter bodies or export files. Use independent credentials and the least permissions possible.

| Credential | Target | Details |
| --- | --- | --- |
| Ollama | Six Ollama model nodes | Base URL reachable from n8n, ordinarily `http://host.docker.internal:11434` in this host/container layout; model `qwen3:8b` |
| GitHub MCP | Repository Analyst MCP Client | Bearer authentication with a token authorized for the intended read-only source repository and supported MCP endpoint; select read-only tools |
| Runner | Test Runner HTTP Request | Header Auth name `Authorization`, value `Bearer YOUR_LOCAL_RUNNER_TOKEN` |
| GitHub delivery | GitHub Delivery REST nodes and Delivery Recovery | Header Auth name `Authorization`, value `Bearer YOUR_GITHUB_PAT`; prefer fine-grained, restricted to your private lab repo, Contents and Pull requests read/write as required by the REST endpoints |

Never include the placeholder words as the actual values. If using a Bearer Auth credential type for MCP, follow its token field semantics (token itself, not a doubled Bearer prefix). Verify required permissions using GitHub's REST endpoint documentation and token support. Do not use your delivery credential in the AI repository-analysis tool.

Useful references: [n8n credential documentation](https://docs.n8n.io/credentials/), [GitHub token management](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/managing-your-personal-access-tokens), [fine-grained endpoint permissions](https://docs.github.com/en/rest/authentication/permissions-required-for-fine-grained-personal-access-tokens), [Docker resource constraints](https://docs.docker.com/engine/containers/resource_constraints/).

## 4. Create evidence tables and import workflows

Create the six tables exactly as specified in [data-model.md](data-model.md). Start with empty data; historical IDs in the screenshots are not fixture data for your new instance.

Import each JSON from `workflows/` into its own named workflow. Suggested order:

1. Repository Analyst, Implementation Planner, Code Generator, Test Runner, Debug & Repair, Code Review.
2. Engineering Pipeline, Human Approval, GitHub Delivery.
3. Orchestrator, Control Center, Delivery Recovery, Operations Analytics, Evidence Audit.

After importing all workflows:

- Re-select the appropriate **Data Table** in every Data Table node, including updates and all retrievals. Refresh schema mapping (especially `tested_files_json`).
- Re-select workflow targets and verify input mappings in every Execute Sub-workflow and AI Workflow Tool node. Original instance IDs need not match your new IDs.
- Bind the credentials above to their corresponding nodes. Confirm model and endpoint values.
- Confirm the calling trigger is connected to the input-validation path, not an unconnected node. Enable/publish callable workflows as required by your n8n version, with no public-facing triggers.
- Inspect all JavaScript, expressions and manual sample values before executing. Keep the application-level validation and confirmation gates intact.

### Repository bindings

The original analysis target prompt is `jonathanprogram2/agentforge`; original delivery target is `jonathanprogram2/CodeOps-Lab`. The latter is capitalized in GitHub API metadata but lowercased in several stored comparisons. These are **different repository roles**. For your own instance, choose your own authorized sources and private lab.

Review and replace the source repository in **Repository Analyst** agent prompt. In **Human Approval**, update Verify Approval Evidence's target owner/repo. In **GitHub Delivery**, review Validate Delivery Approval, Validate Delivery Evidence, Verify Lab Repository, Build Delivery Outcome, all seven GitHub REST URL nodes, and the PR body/branch logic. Match the canonical full name exactly where case-sensitive, and normalized lowercase only where the code explicitly normalizes it. Keep the private/main/not-archived restriction. Update Evidence Audit's repository expectation to match. Search JSON for both original owner/repo spellings to find remaining references.

**Delivery Recovery is not a general-purpose repair workflow.** It is a preserved incident-specific example for original delivery 54, approval 51, candidate 40, review 49, run 48 and PR #1. Do not execute it unchanged on a fresh install. A new recovery implementation must verify the corresponding new delivery and remote PR evidence, not substitute arbitrary IDs or delete records to bypass checks.

## 5. Demonstrate a fresh candidate

The documented contract is `normalize_model_name-v1`; the runner is intentionally not a generic code execution service.

In the Orchestrator's local chat, send:

```text
/generate Implement normalize_model_name(name: str) -> str in solution.py.
Strip leading/trailing whitespace, return the lowercase result, and raise
ValueError for empty or whitespace-only input. Create pytest tests in
test_solution.py, including valid and invalid inputs.
```

Check that the agent called Code Generator and stored a new validated candidate. Inspect its exact files; schema validation is not proof of correctness.

In Control Center's Select Control Request node, fill the appropriate fields:

| Operation | Values |
| --- | --- |
| Inspect | action: inspect_candidate; candidate_id: actual ID; reviewed: false; confirmation: empty |
| Engineer | action: run_engineering; candidate_id: actual ID; reviewed: true only after genuine inspection; confirmation: RUN ENGINEERING ID |
| Approve | action: record_review_decision; review_id: actual passed/eligible review ID; decision: approve; reviewer: your label; reason: actual review rationale; confirmation: APPROVE REVIEW ID |
| Reject | action: record_review_decision; review_id: actual review ID; decision: reject; reviewer and reason: actual values; confirmation: REJECT REVIEW ID |
| Deliver | action: deliver_approved; approval_id: actual approved ID; pr_mode: standard or draft; confirmation: DELIVER APPROVAL ID AS STANDARD PR or DELIVER APPROVAL ID AS DRAFT PR |

Use the actual numeric IDs instead of ID. Clear unrelated fields. Do not set approvals to true or manufacture IDs to skip checks. If a repair is proposed, inspect the new candidate and run engineering on that new ID. If a test fails or a review reports concerns, pause and investigate.

Verify that both suites pass, test record includes tested files, review record references the same candidate/run, approval stores the matching reviewed files, and delivery creates a single PR with the correct branch and commit SHA. Leave the PR open for manual review; this platform never merges programmatically.

## 6. Validate and report

Use `inspect_candidate`, Operations Analytics and Evidence Audit to inspect newly generated evidence. The original archive's [operations report](../evidence/operations-report.json) and [audit](../evidence/evidence-audit.json) are reference results, not current execution data.

Test a bad confirmation, duplicate delivery, rejected decision, and mismatched evidence in a disposable lab or copied evidence fixture. Do not modify actual historical records to create failures. See [validation guide](validation.md).

## 7. Shut down

Stop the local broker with Ctrl+C. If needed, from infrastructure run `docker compose stop`. This preserves named volumes. Do not run destructive volume removal against valuable state. Keep the encryption key and credentials private.
