import json
import unittest
from unittest.mock import patch
from runner_server import validate, execute

def candidate():
    return {"candidate_id": "123", "files_json": json.dumps([
        {"path": "solution.py", "content": "def normalize_model_name(name): return name.strip().lower()"},
        {"path": "test_solution.py", "content": "def test_ok(): assert True"},
    ])}

class BrokerTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(validate(candidate())[0], "123")
    def test_invalid_path(self):
        p = candidate()
        files = json.loads(p["files_json"])
        files[0]["path"] = "../solution.py"
        p["files_json"] = json.dumps(files)
        with self.assertRaises(ValueError):
            validate(p)
    def test_duplicate(self):
        p = candidate()
        files = json.loads(p["files_json"])
        files[1]["path"] = "solution.py"
        p["files_json"] = json.dumps(files)
        with self.assertRaises(ValueError):
            validate(p)
    def test_wrong_type(self):
        with self.assertRaises(ValueError):
            validate({"candidate_id":"123","files_json":[]})
    @patch("runner_server.run_suite", side_effect=[{"status":"passed"}, {"status":"failed"}])
    def test_independent_failure(self, mocked):
        self.assertEqual(execute(candidate())["status"], "failed")
        self.assertEqual(mocked.call_count, 2)
    @patch("runner_server.run_suite", return_value={"status":"passed"})
    def test_both_pass(self, mocked):
        self.assertEqual(execute(candidate())["status"], "passed")
    @patch("runner_server.run_suite", side_effect=[{"status":"timeout"}, {"status":"passed"}])
    def test_timeout(self, mocked):
        self.assertEqual(execute(candidate())["status"], "timeout")

if __name__ == "__main__":
    unittest.main()
