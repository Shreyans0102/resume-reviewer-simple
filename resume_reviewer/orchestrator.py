"""
Agent Orchestrator for the resume reviewer.

Design:
- React-style loop: Given user input + context, decide tool(s) to invoke.
- Human-in-the-loop: if insufficient info or low confidence, ask for clarification.
- Bedrock-ready: decouple LLM provider; add placeholders for AgentCore Observability.

Notes on patterns from AgentCore samples:
- Tool abstractions that expose name(), input schema, and invoke() returning
  structured results. Errors are caught and logged, with typed outputs.
- Memory: Context is passed into tool calls and updated with results.
- Observability: we emit decision logs; hook to tracing can be added later.
"""
from __future__ import annotations
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from rich.console import Console
from rich.table import Table

from .context import InMemoryContextStore, ContextItem
from .bedrock_llm import BedrockLLM

console = Console()


@dataclass
class OrchestratorDecision:
    action: str
    reason: str
    tool_name: Optional[str] = None
    tool_inputs: Optional[Dict[str, Any]] = None


class Orchestrator:
    def __init__(self, tools: Dict[str, Any], context_store: InMemoryContextStore, llm: BedrockLLM | None = None):
        self.tools = tools
        self.context = context_store
        self.llm = llm or BedrockLLM()

    def _log_decision(self, session_id: str, decision: OrchestratorDecision) -> None:
        table = Table(title="Decision")
        table.add_column("Field")
        table.add_column("Value")
        table.add_row("action", decision.action)
        table.add_row("reason", decision.reason)
        table.add_row("tool_name", str(decision.tool_name))
        table.add_row("tool_inputs", str(decision.tool_inputs))
        console.print(table)
        self.context.add(session_id, ContextItem(key="last_decision", value=decision.__dict__, source="orchestrator"))

    def decide(self, session_id: str, user_query: str) -> OrchestratorDecision:
        q_lower = user_query.lower()

        if any(k in q_lower for k in ["linkedin", "profile"]):
            return OrchestratorDecision(
                action="invoke_tool",
                reason="User mentioned LinkedIn; route to LinkedIn PDF reader.",
                tool_name="linkedin_pdf",
                tool_inputs={}
            )
        if any(k in q_lower for k in ["github", "repos", "stars"]):
            return OrchestratorDecision(
                action="invoke_tool",
                reason="User mentioned GitHub; route to GitHub PDF reader.",
                tool_name="github_pdf",
                tool_inputs={}
            )
        if any(k in q_lower for k in ["scholar", "citations", "h-index"]):
            return OrchestratorDecision(
                action="invoke_tool",
                reason="User mentioned Scholar; route to Scholar PDF reader.",
                tool_name="scholar_pdf",
                tool_inputs={}
            )
        if any(k in q_lower for k in ["arxiv", "paper", "preprint"]):
            return OrchestratorDecision(
                action="invoke_tool",
                reason="User mentioned a paper; route to ArXiv PDF reader.",
                tool_name="arxiv_pdf",
                tool_inputs={}
            )

        if not self.context.get(session_id, "resume_summary"):
            return OrchestratorDecision(
                action="invoke_tool",
                reason="No resume summary yet; parse resume first.",
                tool_name="linkedin_pdf",
                tool_inputs={}
            )

        # LLM-assisted routing placeholder: ask model to suggest next tool
        llm_resp = self.llm.generate(
            prompt=(
                "You are routing tools for a resume reviewer. Given query: '"
                + user_query
                + "', choose one of [linkedin, github, scholar, arxiv, ask_human] and explain briefly."
            )
        )
        self.context.add(session_id, ContextItem(key="llm_route_explanation", value=llm_resp.get("output"), source="llm"))
        return OrchestratorDecision(
            action="ask_human",
            reason="Ambiguous query; need clarification for next step.",
            tool_name="human_in_loop",
            tool_inputs={"question": "What would you like to analyze next? LinkedIn, GitHub, Scholar, or a paper?"}
        )

    def run_once(self, session_id: str, user_query: str, attachments: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        decision = self.decide(session_id, user_query)
        self._log_decision(session_id, decision)

        if decision.action == "invoke_tool" and decision.tool_name:
            tool = self.tools.get(decision.tool_name)
            if not tool:
                raise ValueError(f"Tool {decision.tool_name} not registered")
            inputs = dict(decision.tool_inputs or {})
            if attachments:
                inputs.update(attachments)
            result = tool.invoke(session_id=session_id, context=self.context, **inputs)
            return {"decision": decision.__dict__, "result": result}
        elif decision.action == "ask_human" and decision.tool_name:
            tool = self.tools.get(decision.tool_name)
            result = tool.invoke(session_id=session_id, context=self.context, **(decision.tool_inputs or {}))
            return {"decision": decision.__dict__, "result": result}
        else:
            return {"decision": decision.__dict__, "result": {"message": "No action taken"}}
