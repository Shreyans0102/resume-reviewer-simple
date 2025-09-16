from __future__ import annotations
"""
LinkedIn PDF Reader Tool

Input:
- pdf_path: str (path to LinkedIn profile PDF)

Output (data):
- summary: str
- skills: list[str]
- roles: list[dict]  # title, company, dates

Notes:
- Minimal parsing using pdfplumber (lightweight). In a real implementation,
  add robust extraction and optional LLM summarization (via Bedrock).
"""
from typing import Any, Dict, List
import pdfplumber
from .base import BaseTool


class LinkedInPDFReader(BaseTool):
    def name(self) -> str:
        return "linkedin_pdf"

    def invoke(self, session_id: str, context, **kwargs) -> Dict[str, Any]:
        pdf_path = kwargs.get("linkedin_pdf") or kwargs.get("pdf_path")
        if not pdf_path:
            return {"ok": False, "error": "Missing pdf_path for LinkedIn PDF"}

        text_chunks: List[str] = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    text_chunks.append(text)
        except Exception as e:
            return {"ok": False, "error": f"Failed to read PDF: {e}"}

        full_text = "\n".join(text_chunks)
        skills = [w.strip() for w in ["Python", "AWS", "ML", "NLP"] if w in full_text]
        roles = []
        for line in full_text.splitlines():
            if " at " in line and any(y in line for y in ["20", "19"]):
                roles.append({"raw": line})

        summary = full_text[:1000]
        result = {"summary": summary, "skills": skills, "roles": roles}
        self._record(session_id, context, key="linkedin_profile", value=result)
        if "resume_summary" not in context.as_dict(session_id):
            context.add(session_id, item=context.get_all(session_id)[-1])
        return {"ok": True, "data": result}
