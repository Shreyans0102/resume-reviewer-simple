from __future__ import annotations
"""
Human-in-the-loop tool: asks a clarifying question via CLI.
Replaceable with a UI or callback mechanism.
"""
from typing import Any, Dict
from .base import BaseTool


class HumanInLoopTool(BaseTool):
    def name(self) -> str:
        return "human_in_loop"

    def invoke(self, session_id: str, context, **kwargs) -> Dict[str, Any]:
        question = kwargs.get("question", "Could you clarify your request?")
        try:
            answer = input(f"[HITL] {question} ")
        except EOFError:
            answer = ""
        result = {"question": question, "answer": answer}
        self._record(session_id, context, key="human_feedback", value=result)
        return {"ok": True, "data": result}
