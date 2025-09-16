"""
Base tool interface, echoing patterns in AgentCore tool abstractions.
Each tool exposes:
- name: unique string
- input schema: documented in docstring
- invoke(session_id, context, **kwargs): returns structured dict

Tools operate on local PDFs only.
"""
from __future__ import annotations
from typing import Any, Dict
from dataclasses import dataclass

from ..context import InMemoryContextStore, ContextItem


@dataclass
class ToolResult:
    ok: bool
    data: Dict[str, Any]
    error: str | None = None


class BaseTool:
    def name(self) -> str:
        raise NotImplementedError

    def invoke(self, session_id: str, context: InMemoryContextStore, **kwargs) -> Dict[str, Any]:
        raise NotImplementedError

    def _record(self, session_id: str, context: InMemoryContextStore, key: str, value: Any) -> None:
        context.add(session_id, ContextItem(key=key, value=value, source=self.name()))
