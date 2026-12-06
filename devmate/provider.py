"""
Model provider layer.

The agent loop only talks to the ModelProvider interface, so Gemini can be
swapped for Ollama (local, free) or any other backend without touching the
loop, tools, or CLI.

Uses the current `google-genai` SDK (REST transport). The legacy
`google-generativeai` package cannot do function calling on Gemini 3.x
models (thought signatures) and is deprecated.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from google import genai
from google.genai import types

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
    """Gemini via the google-genai SDK, with function calling."""

    def __init__(self, model_name: str):
        key = gemini_api_key()
        if not key:
            raise MissingKeyError(
                "GEMINI_API_KEY is not set. Get a free key at "
                "https://aistudio.google.com/app/apikey and run:\n"
                '  setx GEMINI_API_KEY "<your-key>"   (then open a new terminal)'
            )
        self.client = genai.Client(api_key=key)
        self.model_name = model_name
        self._chat = None

    def start_chat(self, system_prompt: str) -> None:
        self._chat = self.client.chats.create(
            model=self.model_name,
            config=types.GenerateContentConfig(
                system_instruction=system_prompt,
                tools=[{"function_declarations": declarations()}],
            ),
        )

    def send(self, message: str) -> ModelReply:
        return self._parse(self._chat.send_message(message))

    def send_tool_results(self, results: list[tuple[str, str]]) -> ModelReply:
        parts = [
            types.Part(
                function_response=types.FunctionResponse(
                    name=name, response={"result": result}
                )
            )
            for name, result in results
        ]
        return self._parse(self._chat.send_message(parts))

    @staticmethod
    def _parse(response) -> ModelReply:
        reply = ModelReply()
        for candidate in response.candidates or []:
            for part in candidate.content.parts or []:
                if part.text:
                    reply.text += part.text
                elif part.function_call:
                    fc = part.function_call
                    reply.tool_calls.append(
                        ToolCall(name=fc.name, args=dict(fc.args or {}))
                    )
        return reply
