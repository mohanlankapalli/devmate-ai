"""Tests for the agent loop with a scripted fake provider."""

from devmate.agent import Agent
from devmate.config import Config
from devmate.permissions import Decision, PermissionGate
from devmate.provider import ModelReply, ToolCall
from devmate.sessions import SessionLog


class ScriptedProvider:
    """Returns a fixed sequence of replies, records what was sent."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.sent_messages = []
        self.tool_results = []

    def start_chat(self, system_prompt):
        self.system_prompt = system_prompt

    def send(self, message):
        self.sent_messages.append(message)
        return self.replies.pop(0)

    def send_tool_results(self, results):
        self.tool_results.append(results)
        return self.replies.pop(0)


def make_agent(tmp_path, replies, decision=Decision.ALLOW):
    cfg = Config()
    cfg.allowed_roots = [str(tmp_path)]
    gate = PermissionGate(cfg, ask=lambda req: decision)
    log = SessionLog(session_id="test")
    provider = ScriptedProvider(replies)
    agent = Agent(provider, gate, log)
    agent.start("system prompt")
    return agent, provider


def test_plain_reply_no_tools(tmp_path):
    agent, provider = make_agent(tmp_path, [ModelReply(text="hello")])
    assert agent.run("hi") == "hello"
    assert provider.sent_messages[-1] == "hi"


def test_tool_call_then_answer(tmp_path):
    (tmp_path / "note.txt").write_text("the answer is 42", encoding="utf-8")
    agent, provider = make_agent(
        tmp_path,
        [
            ModelReply(tool_calls=[ToolCall(name="read_file", args={"path": str(tmp_path / "note.txt")})]),
            ModelReply(text="the answer is 42"),
        ],
    )
    answer = agent.run("read note.txt and tell me the answer")
    assert "42" in answer
    # tool result was fed back to the provider
    name, result = provider.tool_results[0][0]
    assert name == "read_file"
    assert "42" in result


def test_denied_tool_still_completes(tmp_path):
    agent, provider = make_agent(
        tmp_path,
        [
            ModelReply(tool_calls=[ToolCall(name="run_command", args={"command": "echo hi"})]),
            ModelReply(text="ok, command was denied"),
        ],
        decision=Decision.DENY,
    )
    answer = agent.run("run echo hi")
    name, result = provider.tool_results[0][0]
    assert result.startswith("Permission denied")
    assert "denied" in answer


def test_runaway_guard(tmp_path):
    replies = [ModelReply(tool_calls=[ToolCall(name="list_dir", args={"path": str(tmp_path)})])] * 100
    agent, _ = make_agent(tmp_path, replies)
    answer = agent.run("loop forever")
    assert "runaway guard" in answer
