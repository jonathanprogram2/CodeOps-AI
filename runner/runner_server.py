"""Local-only broker for the normalize_model_name coding lab."""
import argparse
import http.server
import json
import os
import re
import secrets
import subprocess
import threading
import uuid

IMAGE = "codeops-sandbox:0.1"
MAX_BODY = 64 * 1024
LOCK = threading.Lock()

def validate(payload):
    if not isinstance(payload, dict) or set(payload) != {"candidate_id", "files_json"}:
        raise ValueError("Expected candidate_id and files_json only")
    cid = payload["candidate_id"]
    if not isinstance(cid, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,80}", cid):
        raise ValueError("Invalid candidate_id")
    if not isinstance(payload["files_json"], str):
        raise ValueError("files_json must be a JSON string")
    files = json.loads(payload["files_json"])
    if not isinstance(files, list) or len(files) != 2:
        raise ValueError("Exactly two files required")
    paths = set()
    for f in files:
        if not isinstance(f, dict) or set(f) != {"path", "content"}:
            raise ValueError("Invalid file object")
        path, content = f["path"], f["content"]
        if path not in ("solution.py", "test_solution.py") or path in paths:
            raise ValueError("File path not allowed or duplicated")
        if not isinstance(content, str) or not content.strip() or len(content.encode("utf-8")) > 10000:
            raise ValueError("File must be nonempty and at most 10,000 UTF-8 bytes")
        paths.add(path)
    return cid, files

def run_suite(files, suite):
    name = "codeops-job-" + uuid.uuid4().hex
    cmd = [
        "docker", "run", "--rm", "-i", "--name", name, "--pull", "never",
        "--network", "none", "--read-only",
        "--tmpfs", "/work:rw,nosuid,nodev,noexec,size=32m,mode=1777",
        "--tmpfs", "/tmp:rw,nosuid,nodev,noexec,size=16m,mode=1777",
        "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
        "--pids-limit", "64", "--memory", "384m", "--cpus", "1",
        "--user", "65532:65532", "--log-driver", "local",
        "--log-opt", "max-size=1m", "--log-opt", "max-file=1", "--log-opt", "compress=false",
        IMAGE,
    ]
    raw = bytearray()
    total = 0
    try:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                             stderr=subprocess.STDOUT)
        def drain():
            nonlocal total
            while chunk := p.stdout.read(4096):
                total += len(chunk)
                raw.extend(chunk[:max(0, 16384 - len(raw))])
        def send():
            try:
                p.stdin.write(json.dumps({"suite": suite, "files": files}).encode())
                p.stdin.close()
            except OSError:
                pass
        reader = threading.Thread(target=drain, daemon=True)
        writer = threading.Thread(target=send, daemon=True)
        reader.start()
        writer.start()
        p.wait(timeout=35)
        reader.join(timeout=3)
        writer.join(timeout=1)
        if reader.is_alive() or total > 16384:
            return {"status": "runner_error", "output": "Runner output exceeded limit"}
        if p.returncode:
            return {"status": "runner_error", "output": raw.decode(errors="replace")[:8192]}
        result = json.loads(raw)
        if not isinstance(result, dict) or result.get("status") not in ("passed", "failed", "timeout"):
            raise ValueError("Invalid runner result")
        return result
    except subprocess.TimeoutExpired:
        p.kill()
        p.wait(timeout=5)
        return {"status": "timeout", "output": "Container timed out"}
    except (OSError, ValueError) as e:
        return {"status": "runner_error", "output": str(e)[:1000]}
    finally:
        try:
            subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL,
                           stderr=subprocess.DEVNULL, timeout=5)
        except (OSError, subprocess.TimeoutExpired):
            pass

def execute(payload):
    cid, files = validate(payload)
    generated = run_suite(files, "generated")
    acceptance = run_suite(files, "acceptance")
    statuses = {generated["status"], acceptance["status"]}
    status = "passed" if statuses == {"passed"} else next(
        s for s in ("runner_error", "timeout", "failed") if s in statuses)
    return {"candidate_id": cid, "status": status,
            "generated_tests": generated, "acceptance_tests": acceptance,
            "acceptance_profile": "normalize_model_name-v1"}

class Handler(http.server.BaseHTTPRequestHandler):
    def setup(self):
        super().setup()
        self.connection.settimeout(10)
    def reply(self, code, data):
        body = json.dumps(data).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path == "/health":
            self.reply(200, {"status": "ok"})
        else:
            self.reply(404, {"error": "Not found"})
    def do_POST(self):
        if self.path != "/execute":
            return self.reply(404, {"error": "Not found"})
        if not secrets.compare_digest(self.headers.get("Authorization", "").encode("utf-8"),
                                      ("Bearer " + self.server.token).encode("utf-8")):
            return self.reply(401, {"error": "Unauthorized"})
        if self.headers.get_content_type() != "application/json":
            return self.reply(415, {"error": "Expected application/json"})
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if not 0 < size <= MAX_BODY:
                raise ValueError("Invalid body size")
            data = json.loads(self.rfile.read(size))
            validate(data)
        except (ValueError, OSError, TypeError):
            return self.reply(400, {"error": "Invalid candidate payload"})
        if not LOCK.acquire(blocking=False):
            return self.reply(409, {"error": "Runner busy"})
        try:
            self.reply(200, execute(data))
        finally:
            LOCK.release()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    token = os.environ.get("CODEOPS_RUNNER_TOKEN", "")
    if len(token) < 32 or not token.isascii():
        raise SystemExit("Set CODEOPS_RUNNER_TOKEN to a random ASCII token of at least 32 characters.")
    server = http.server.ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    server.token = token
    print(f"CodeOps runner listening on http://127.0.0.1:{args.port}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()

if __name__ == "__main__":
    main()
