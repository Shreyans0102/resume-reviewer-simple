"""
Demo flow for the Resume Reviewer Agent using a minimal AgentCore-inspired design.

Flow:
1) Create session and register tools
2) Load user PDFs (paths passed via CLI args or hardcoded for demo)
3) Orchestrator chooses tools based on query and context
4) Tools parse PDFs and update context
5) Optionally ask human clarifications
6) Produce a compact feedback summary (placeholder)

To run:
    python -m resume_reviewer.main --resume path/to/resume.pdf --linkedin path/to/linkedin.pdf --github path/to/github.pdf

AgentCore notes:
- Swap LLM provider by adding a BedrockLLM client and passing it to Orchestrator.
- Add observability hooks to emit spans/metrics akin to AgentCore samples.
"""
from __future__ import annotations
import argparse
from typing import Dict, Any
from rich.console import Console

from .context import DEFAULT_CONTEXT, ContextItem
from .orchestrator import Orchestrator
from .bedrock_llm import BedrockLLM
from .tools.linkedin_pdf_reader import LinkedInPDFReader
from .tools.github_pdf_reader import GitHubPDFReader
from .tools.scholar_pdf_reader import ScholarPDFReader
from .tools.arxiv_pdf_reader import ArxivPDFReader
from .tools.human_in_loop import HumanInLoopTool

console = Console()


def register_tools() -> Dict[str, Any]:
    tools = {
        "linkedin_pdf": LinkedInPDFReader(),
        "github_pdf": GitHubPDFReader(),
        "scholar_pdf": ScholarPDFReader(),
        "arxiv_pdf": ArxivPDFReader(),
        "human_in_loop": HumanInLoopTool(),
    }
    return tools


def main():
    parser = argparse.ArgumentParser(description="Resume Reviewer Agent Demo")
    parser.add_argument("--query", type=str, default="review my resume", help="User request")
    parser.add_argument("--resume", type=str, help="Path to resume PDF")
    parser.add_argument("--linkedin", type=str, help="Path to LinkedIn PDF")
    parser.add_argument("--github", type=str, help="Path to GitHub PDF")
    parser.add_argument("--scholar", type=str, help="Path to Scholar PDF")
    parser.add_argument("--arxiv", type=str, help="Path to ArXiv PDF")
    args = parser.parse_args()

    tools = register_tools()
    llm = BedrockLLM()  # Swap model via BedrockLLM(model_id="<model>")
    orchestrator = Orchestrator(tools=tools, context_store=DEFAULT_CONTEXT, llm=llm)

    session_id = DEFAULT_CONTEXT.create_session()
    console.print(f"Session: {session_id}")

    if args.resume:
        DEFAULT_CONTEXT.add(session_id, ContextItem(key="resume_path", value=args.resume, source="user"))
    attachments: Dict[str, Any] = {}
    if args.linkedin:
        attachments["linkedin_pdf"] = args.linkedin
    if args.github:
        attachments["github_pdf"] = args.github
    if args.scholar:
        attachments["scholar_pdf"] = args.scholar
    if args.arxiv:
        attachments["arxiv_pdf"] = args.arxiv

    out = orchestrator.run_once(session_id=session_id, user_query=args.query, attachments=attachments)
    console.print(out)

    ctx = DEFAULT_CONTEXT.as_dict(session_id)
    feedback = {
        "overall_skills": list(set(sum([v.get("skills", []) for k, v in ctx.items() if isinstance(v, dict)], []))),
        "linkedIn_roles": ctx.get("linkedin_profile", {}).get("roles", []) if isinstance(ctx.get("linkedin_profile"), dict) else [],
        "github_languages": ctx.get("github_profile", {}).get("top_languages", []) if isinstance(ctx.get("github_profile"), dict) else [],
        "scholar_metrics": ctx.get("scholar_profile", {}).get("metrics", {}) if isinstance(ctx.get("scholar_profile"), dict) else {},
        "papers": ctx.get("paper_summary", {}) if isinstance(ctx.get("paper_summary"), dict) else {},
    }
    console.rule("Feedback Summary")
    console.print(feedback)


if __name__ == "__main__":
    main()
