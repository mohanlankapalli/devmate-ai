"""
The agent loop.

This is the heart of DevMate: model decides (reply | call a tool),
the loop executes tool calls through the permission gate, feeds results
back, and repeats until the model produces a final text answer.

The loop depends only on the ModelProvider interface and the tools module,
so swapping Gemini for Ollama later is a one-class change.
"""

from __future__ import annotations

from .permissions import PermissionGate
from .provider import ModelProvider
from .sessions import SessionLog
from .tools import execute

# Safety rails on the loop itself:
MAX_TOOL_ROUNDS = 40  # hard stop for runaway tool chains


class Agent:
    def __init__(
        self,
        provider: ModelProvider,
        gate: PermissionGate,
        log: SessionLog,
        on_tool_call=None,   # callback(name, args) for UI display
        on_tool_result=None, # callback(name, result) for UI display
    ):
        self.provider = provider
        self.gate = gate
        self.log = log
        self.on_tool_call = on_tool_call or (lambda name, args: None)
        self.on_tool_result = on_tool_result or (lambda name, result: None)

    def start(self, system_prompt: str) -> None:
        self.provider.start_chat(system_prompt)
        self.log.log("session_start", {"session_id": self.log.session_id})

    def run(self, user_message: str) -> str:
        """Handle one user turn; returns the assistant's final text."""
        self.log.user_message(user_message)
        reply = self.provider.send(user_message)

        rounds = 0
        while reply.has_tool_calls:
            rounds += 1
            if rounds > MAX_TOOL_ROUNDS:
                msg = f"Stopped after {MAX_TOOL_ROUNDS} tool rounds (runaway guard)."
                self.log.assistant_message(msg)
                return msg

            results: list[tuple[str, str]] = []
            for call in reply.tool_calls:
                self.on_tool_call(call.name, call.args)
                self.log.tool_call(call.name, call.args)
                result = execute(self.gate, call.name, call.args)
                self.on_tool_result(call.name, result)
                self.log.tool_result(call.name, result)
                results.append((call.name, result))

            reply = self.provider.send_tool_results(results)

        self.log.assistant_message(reply.text)
        return reply.text
