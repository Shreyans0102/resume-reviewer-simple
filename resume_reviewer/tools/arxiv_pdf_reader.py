from __future__ import annotations
"""
ArXiv Paper PDF Reader Tool (local PDFs only)

Input:
- pdf_path: str (path to paper PDF)

Output (data):
- title_guess: str
- keywords_guess: list[str]
- abstract_guess: str
"""
from typing import Any, Dict, List
import pdfplumber
from .base import BaseTool


class ArxivPDFReader(BaseTool):
    def name(self) -> str:
        return "arxiv_pdf"

    def invoke(self, session_id: str, context, **kwargs) -> Dict[str, Any]:
        pdf_path = kwargs.get("arxiv_pdf") or kwargs.get("pdf_path")
        if not pdf_path:
            return {"ok": False, "error": "Missing pdf_path for ArXiv PDF"}

        text_chunks: List[str] = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages[:2]:
                    text = page.extract_text() or ""
                    text_chunks.append(text)
        except Exception as e:
            return {"ok": False, "error": f"Failed to read PDF: {e}"}

        first_pages = "\n".join(text_chunks)
        title_guess = first_pages.splitlines()[0].strip() if first_pages.strip() else "Unknown Title"
        abstract_guess = "".join(
            line + "\n" for line in first_pages.splitlines() if line.lower().startswith("abstract")
        )[:1200]
        keywords_guess = [w for w in ["LLM", "agent", "retrieval", "vision", "RL"] if w.lower() in first_pages.lower()]

        result = {"title_guess": title_guess, "keywords_guess": keywords_guess, "abstract_guess": abstract_guess}
        self._record(session_id, context, key="paper_summary", value=result)
        return {"ok": True, "data": result}
