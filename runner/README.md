# CodeOps AI — Test Runner (lab v0.1)

Purpose: test the persisted Python candidate for the normalize_model_name exercise. This is a prototype for reviewed development code, not a hardened multi-tenant service. Do not execute unknown or hostile code. No general-purpose command input, Docker socket mount, host filesystem mount, or credentials inside the child container.

## Windows / PowerShell

Extract this folder into your existing n8n-local folder. Open PowerShell there:

```powershell
cd codeops-runner
python -m unittest test_broker -v
docker build -t codeops-sandbox:0.1 .
$env:CODEOPS_RUNNER_TOKEN = [guid]::NewGuid().ToString("N") + [guid]::NewGuid().ToString("N")
# Copy the token locally into an n8n Header Auth credential; never share it.
$env:CODEOPS_RUNNER_TOKEN
python runner_server.py
```

Keep the server terminal open. In a second terminal, run:
```powershell
Invoke-RestMethod http://localhost:8765/health
cd ~/n8n-local
docker compose exec n8n node -e "fetch('http://host.docker.internal:8765/health').then(r=>r.text()).then(console.log).catch(console.error)"
```

If the Docker health call fails, stop and diagnose networking; do not expose the service to your LAN. The broker binds to Windows loopback only. Docker Desktop networking behavior may vary.

## Endpoint

POST /execute, Content-Type application/json, Authorization: Bearer <local random token>.
Body: a candidate_id string and files_json string containing two objects with path/content. Only solution.py and test_solution.py are accepted. The user must review the candidate before running. Both suites use separate disposable containers; the acceptance suite doesn't load the generated tests. Acceptance checks are specific to normalize_model_name-v1, not a generic grader. Code must never be automatically applied to a repository.

Response: candidate_id, status (passed, failed, timeout, runner_error), generated_tests, acceptance_tests, acceptance_profile. Status means both pytest invocations reported success, not proof of safety, correctness, or general coding ability. Never treat a candidate-generated test as independent evidence. Stop the server with Ctrl+C after the lab. If containers are left behind, inspect with docker ps -a and remove only matching codeops-job-* containers.

## Validation scope
Broker tests use mocked Docker execution. Docker build and actual container behavior must be verified on the user's machine.
