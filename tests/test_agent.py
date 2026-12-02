"""Agent-loop tests with a fake model client (no API key or network needed)."""
import json
from types import SimpleNamespace

import pytest

from sql_analyst.agent import run_analyst


def usage():
    return SimpleNamespace(total_tokens=10, input_tokens=7, output_tokens=3)


def tool_call(name, args, call_id="c1"):
    return SimpleNamespace(type="function_call", name=name, arguments=json.dumps(args), call_id=call_id)


class FakeClient:
    """Replays a scripted list of responses and records what the agent sent."""

    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.sent = []
        self.responses = self

    def create(self, **kwargs):
        self.sent.append(kwargs)
        output, text = self.outputs.pop(0)
        return SimpleNamespace(id=f"r{len(self.sent)}", status="completed", usage=usage(),
                               output=output, output_text=text)


def test_tool_result_is_fed_back_and_answer_returned(tmp_path):
    calls = []
    functions = {"run_sql": lambda query: calls.append(query) or {"ok": True, "rows": [{"n": 9}]}}
    client = FakeClient([([tool_call("run_sql", {"query": "SELECT 9 AS n"})], ""),
                         ([], "There are 9.")])
    log = tmp_path / "log.jsonl"

    answer = run_analyst(client, functions, "How many?", log_filename=str(log))

    assert answer == "There are 9."
    assert calls == ["SELECT 9 AS n"]
    fed_back = client.sent[1]["input"][0]
    assert fed_back["type"] == "function_call_output"
    assert json.loads(fed_back["output"])["rows"] == [{"n": 9}]
    assert client.sent[1]["previous_response_id"] == "r1"

    events = [json.loads(line)["event"] for line in log.read_text().splitlines()]
    assert events == ["run_start", "model_response", "tool_call", "tool_result", "model_response", "run_end"]


def test_tool_exceptions_become_errors_the_model_can_see(tmp_path):
    def broken(query):
        raise ValueError("boom")
    client = FakeClient([([tool_call("run_sql", {"query": "x"})], ""), ([], "done")])

    run_analyst(client, {"run_sql": broken}, "q", log_filename=str(tmp_path / "log.jsonl"))

    output = json.loads(client.sent[1]["input"][0]["output"])
    assert output == {"ok": False, "error": "boom"}


def test_unknown_tool_name_is_reported_not_crashed(tmp_path):
    client = FakeClient([([tool_call("delete_everything", {})], ""), ([], "done")])
    run_analyst(client, {}, "q", log_filename=str(tmp_path / "log.jsonl"))
    assert json.loads(client.sent[1]["input"][0]["output"])["ok"] is False


def test_stops_after_max_steps(tmp_path):
    client = FakeClient([([tool_call("run_sql", {"query": "x"})], "")] * 3)
    with pytest.raises(RuntimeError, match="maximum steps"):
        run_analyst(client, {"run_sql": lambda query: {"ok": True}}, "q",
                    max_steps=3, log_filename=str(tmp_path / "log.jsonl"))
