import importlib.util
import json
import os
import subprocess
import sys
import tempfile
import types
import unittest
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


def load_module(module_name, relative_path):
    module_path = REPOSITORY_ROOT / relative_path
    spec = importlib.util.spec_from_file_location(module_name, module_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class PythonTaskRegressionTests(unittest.TestCase):
    def test_count_task_ignores_nullable_function_names(self):
        module = load_module(
            "count_uniswap_task",
            "function-tasks/count_uniswap_tx/py/src/task.py",
        )
        response = {
            "status": "1",
            "message": "OK",
            "result": [
                {"functionName": "ethUnoswap(uint256)"} for _ in range(11)
            ]
            + [{"functionName": None}, {}],
        }

        self.assertTrue(module.count_uniswap_transaction(response))

    def test_proof_of_funds_uses_exact_integer_comparison(self):
        module = load_module(
            "proof_of_funds_task",
            "function-tasks/proof_of_funds/py/src/task.py",
        )
        threshold = str(1000 * (10**18))

        self.assertFalse(
            module.proof_of_fund(
                {"status": "1", "message": "OK", "result": threshold}
            )
        )
        self.assertTrue(
            module.proof_of_fund(
                {
                    "status": "1",
                    "message": "OK",
                    "result": str(int(threshold) + 1),
                }
            )
        )
        self.assertFalse(
            module.proof_of_fund(
                {"status": "1", "message": "OK", "result": "not-a-number"}
            )
        )

    def test_client_returns_none_for_missing_transcript(self):
        sys.path.insert(0, str(REPOSITORY_ROOT))
        try:
            client_module = load_module("truebit_client", "truebit_client.py")
        finally:
            sys.path.pop(0)

        client = client_module.TruebitClient(api_key=None)
        self.assertIsNone(client.get_transcript_hash({}))
        self.assertIsNone(client.get_transcript_hash({"transcript": None}))
        self.assertEqual(
            client.get_transcript_hash(
                {
                    "transcript": [
                        {"type": "execution_completed", "transcriptHash": "0xabc"}
                    ]
                }
            ),
            "0xabc",
        )

        response = unittest.mock.Mock()
        response.json.return_value = {"ok": True}
        with patch.object(client.session, "request", return_value=response) as request:
            self.assertEqual(client._request("GET", "/health"), {"ok": True})
        request.assert_called_once_with(
            "GET",
            "https://run.truebit.network/health",
            timeout=client_module.DEFAULT_TIMEOUT_SECONDS,
            allow_redirects=False,
        )
        client.close()

    def test_airdrop_uses_the_initial_balance_on_fallback(self):
        dotenv_stub = types.SimpleNamespace(load_dotenv=lambda: None)
        with patch.dict(sys.modules, {"dotenv": dotenv_stub}):
            module = load_module("airdrop", "airdrop.py")

        class FakeClient:
            def __init__(self, **_kwargs):
                self.responses = iter(
                    [
                        {
                            "clearTextSolution": {
                                "output": {"result": "123456789012345678901"}
                            }
                        },
                        {"clearTextSolution": {"output": False}},
                    ]
                )

            def api_task_execute(self, _data):
                return next(self.responses)

            def function_task_execute(self, _data):
                return next(self.responses)

        output = StringIO()
        with patch.object(module, "TruebitClient", FakeClient), redirect_stdout(output):
            module.run_airdrop(["0x0000000000000000000000000000000000000001"])

        self.assertIn("Airdrop Amount NEW TOKEN 123456789012345678901", output.getvalue())


class JavaScriptTaskRegressionTests(unittest.TestCase):
    def run_task(self, relative_script, payload):
        script_path = REPOSITORY_ROOT / relative_script
        with tempfile.TemporaryDirectory() as temporary_directory:
            temporary_path = Path(temporary_directory)
            (temporary_path / "input.txt").write_text(
                json.dumps(payload), encoding="utf-8"
            )
            subprocess.run(
                ["node", str(script_path)],
                cwd=temporary_path,
                check=True,
                capture_output=True,
                text=True,
            )
            return (temporary_path / "output.txt").read_text(encoding="utf-8")

    def test_count_task_handles_nullable_function_names(self):
        payload = {
            "status": "1",
            "message": "OK",
            "result": [
                {"functionName": "ethUnoswap(uint256)"} for _ in range(11)
            ]
            + [{"functionName": None}],
        }
        output = self.run_task(
            "function-tasks/count_uniswap_tx/js/src/main.js", payload
        )

        self.assertEqual(output, "true")

    def test_proof_of_funds_uses_bigint_and_serializes_output(self):
        payload = {
            "status": "1",
            "message": "OK",
            "result": str(1001 * (10**18)),
        }
        output = self.run_task(
            "function-tasks/proof_of_funds/js/src/main.js", payload
        )

        self.assertEqual(output, "true")


if __name__ == "__main__":
    unittest.main()
