"""
Model provider layer.

The agent loop only talks to the ModelProvider interface, so Gemini can be
swapped for Ollama (local, free) or any other backend without touching the
loop, tools, or CLI.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import google.generativeai as genai

from .config import gemini_api_key
from .tools import declarations


class MissingKeyError(RuntimeError):
    """Raised when GEMINI_API_KEY is not set in the environment."""


@dataclass
class ToolCall:
    """One function call the model wants to make."""

    name: str
    args: dict[str, Any] = field(default_factory=dict)


@dataclass
class ModelReply:
    """A reply is either text, tool calls, or both."""

    text: str = ""
    tool_calls: list[ToolCall] = field(default_factory=list)

    @property
    def has_tool_calls(self) -> bool:
        return bool(self.tool_calls)


class ModelProvider:
    """Common interface the agent loop depends on."""

    def start_chat(self, system_prompt: str) -> None: ...
    def send(self, message: str) -> ModelReply: ...
    def send_tool_results(self, results: list[tuple[str, str]]) -> ModelReply: ...


class GeminiProvider(ModelProvider):
    """Gemini via the google-generativeai SDK, with function calling."""

    def __init__(self, model_name: str):
        key = gemini_api_key()
        if not key:
            raise MissingKeyError(
                "GEMINI_API_KEY is not set. Get a free key at "
                "https://aistudio.google.com/app/apikey and run:\n"
                '  setx GEMINI_API_KEY "<your-key>"   (then open a new terminal)'
            )
        genai.configure(api_key=key)
        self.model = genai.GenerativeModel(
            model_name,
            tools=[{"function_declarations": declarations()}],
        )
        self._chat = None

    def start_chat(self, system_prompt: str) -> None:
        # The SDK has no separate system prompt slot for free-form use,
        # so the system prompt is the first message of the chat.
        self._chat = self.model.start_chat(history=[])
        self._chat.send_message(system_prompt)

    def send(self, message: str) -> ModelReply:
        response = self._chat.send_message(message)
        return self._parse(response)

    def send_tool_results(self, results: list[tuple[str, str]]) -> ModelReply:
        parts = [
            {
                "function_response": {
                    "name": name,
                    "response": {"result": result},
                }
            }
            for name, result in results
        ]
        response = self._chat.send_message(parts)
        return self._parse(response)

    @staticmethod
    def _parse(response) -> ModelReply:
        reply = ModelReply()
        for part in getattr(response, "parts", []) or []:
            if hasattr(part, "text") and part.text:
                reply.text += part.text
            fc = getattr(part, "function_call", None)
            if fc:
                args = {}
                for key, val in (fc.args or {}).items():
                    args[key] = val
                reply.tool_calls.append(ToolCall(name=fc.name, args=args))
        return reply
