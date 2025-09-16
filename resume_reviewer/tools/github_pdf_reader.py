from __future__ import annotations
"""
GitHub Profile PDF Reader Tool

Input:
- pdf_path: str (path to GitHub profile PDF)

Output (data):
- summary: str
- top_languages: list[str]
- repo_mentions: list[str]
"""
from typing import Any, Dict, List
import pdfplumber
from .base import BaseTool


class GitHubPDFReader(BaseTool):
    def name(self) -> str:
        return "github_pdf"

    def invoke(self, session_id: str, context, **kwargs) -> Dict[str, Any]:
        pdf_path = kwargs.get("github_pdf") or kwargs.get("pdf_path")
        if not pdf_path:
            return {"ok": False, "error": "Missing pdf_path for GitHub PDF"}

        text_chunks: List[str] = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    text_chunks.append(text)
        except Exception as e:
            return {"ok": False, "error": f"Failed to read PDF: {e}"}

        full_text = "\n".join(text_chunks)
        langs = [l for l in ["Python", "TypeScript", "Java", "Go", "Rust"] if l in full_text]
        repo_mentions = [line.strip() for line in full_text.splitlines() if "github.com/" in line]
        summary = full_text[:1000]

        result = {"summary": summary, "top_languages": langs, "repo_mentions": repo_mentions}
        self._record(session_id, context, key="github_profile", value=result)
        return {"ok": True, "data": result}
