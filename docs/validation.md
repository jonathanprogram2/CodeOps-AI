# Validation and evidence

[Back to README](../README.md)

## Recorded lab outcomes

The two unmodified historical reports in `evidence/` and twelve screenshots document the completed local project. The report scope is all recorded history on December 22, 2026. Counts include retries, errors and experimental scenarios.

- [Operations report](../evidence/operations-report.json): 3 tasks, 6 candidates, 4 repaired candidate records, 12 runs, 9 passed; acceptance suite passed in 11 of 12 runs. 5 reviews, 5 human decisions (4 approvals, 1 rejection), 3 delivered candidates.
- [Evidence audit](../evidence/evidence-audit.json): 3 of 3 delivery records passed local consistency checks, no flagged records or duplicate delivered candidates, all 7 negative regressions passed.
- Historical report records one review with multiple decisions (review 49). Do not represent past records as if a newer guard had always been present.

### Complete trace example

Candidate 87 / task 86 → test 90 → review 91 → approval 93 → delivery 95 → PR #3. See [sandbox screenshot](../screenshots/06-sandbox-testing.png), [approval](../screenshots/08-human-approval.png), [PR](../screenshots/09-github-pull-request.png) and [audit](../screenshots/11-evidence-audit.png).

A passing test run and empty review findings do not prove security or general correctness. Three timing samples are insufficient for a production latency benchmark.

## Broker tests

Run from `runner/`:

```powershell
python -m unittest test_broker -v
```

The seven mocked broker tests cover valid requests, invalid paths, duplicate names, wrong input types, timeout, both suites passing and independent acceptance failure. These unit tests were re-run during packaging and all seven passed. The Docker image was not built or executed again during packaging; supplied screenshots record earlier actual n8n lab executions.

The independent acceptance suite (`test_acceptance.py`) imports the candidate solution inside its isolated test job. It is not a standalone host-side test for arbitrary source code.

## Negative regression scenarios

These are copied-evidence mutations in the Evidence Audit workflow, not seven live GitHub deliveries.

| Scenario | Expected audit issue |
| --- | --- |
| Unapproved delivery | approval_not_valid |
| Failed acceptance tests | test_evidence_failed |
| Code review findings | review_findings_present |
| Modified candidate code | file_snapshot_mismatch |
| Mismatched testing evidence | test_run_mismatch |
| Incorrect repository | repository_mismatch |
| Invalid commit SHA | invalid_commit_sha |

All seven are recorded as passed in the audit export. Audit checks local stored records; it does not establish that GitHub still contains the same commit or independently verify the truth of a recorded human identity.

## Suggested reconstruction checks

Use your own IDs and lab repo. Maintain truthful historical records.

| Test case | Expected behavior |
| --- | --- |
| Inspect valid candidate | Returns associated test, review, approval, delivery history |
| Engineering without review acknowledgment or exact confirmation | Request rejected |
| Generated + independent suite passes | Route to review; no GitHub write |
| Generated fails, independent passes, attempt zero | Repair proposal only; new candidate requires inspection |
| Independent fails, infrastructure fails or repair limit reached | Manual investigation |
| Reject review | Rejected decision stored; delivery refused |
| Approve after review and passed test evidence | Approved decision stored, no automatic delivery |
| Delivery with invalid confirmation | Control Center rejects request |
| Delivery for rejected record | GitHub Delivery rejects before repository writes |
| Eligible approved fresh candidate | Creates and verifies one candidate-specific PR |
| Repeat delivery for an existing candidate or approval | Existing delivery check blocks another write in serial executions |
| Known branch-created pending record with existing correct PR | Incident-specific recovery can reconcile after verification |

Do not use artificial pass records or delete duplicate-protection history to force a positive delivery. For production extensions, add actual integration tests, concurrency tests, fault injection at remote/local commit boundaries and adversarial sandbox evaluation.
