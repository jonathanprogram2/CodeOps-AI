"""Container entry point: write only the two permitted files and run pytest."""
import json
import os
import pathlib
import subprocess
import sys
import tempfile

def main():
    data = json.load(sys.stdin)
    suite = data["suite"]
    if suite not in {"generated", "acceptance"}:
        raise ValueError("Invalid suite")
    for f in data["files"]:
        if f["path"] not in {"solution.py", "test_solution.py"}:
            raise ValueError("Invalid file path")
        # Never load generated tests into the acceptance-test process.
        if suite == "acceptance" and f["path"] == "test_solution.py":
            continue
        pathlib.Path("/work", f["path"]).write_text(f["content"], encoding="utf-8")
    test = "/work/test_solution.py" if suite == "generated" else "/opt/codeops/test_acceptance.py"
    env = {**os.environ, "PYTHONPATH": "/work", "HOME": "/tmp"}
    with tempfile.TemporaryFile(dir="/tmp") as log:
        try:
            p = subprocess.run(
                [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
                 "--noconftest", test], cwd="/work", env=env,
                stdout=log, stderr=subprocess.STDOUT, timeout=15)
            code = p.returncode
            status = "passed" if code == 0 else "failed"
        except subprocess.TimeoutExpired:
            code, status = None, "timeout"
        log.seek(0)
        output = log.read(8192).decode("utf-8", errors="replace")
    print(json.dumps({"status": status, "exit_code": code, "output": output}))

if __name__ == "__main__":
    main()
