from __future__ import annotations
"""
Google Scholar Profile PDF Reader Tool

Input:
- pdf_path: str (path to Scholar profile PDF)

Output (data):
- summary: str
- metrics: dict (citations, h_index)
- venues: list[str]
"""
from typing import Any, Dict, List
import pdfplumber
from .base import BaseTool


class ScholarPDFReader(BaseTool):
    def name(self) -> str:
        return "scholar_pdf"

    def invoke(self, session_id: str, context, **kwargs) -> Dict[str, Any]:
        pdf_path = kwargs.get("scholar_pdf") or kwargs.get("pdf_path")
        if not pdf_path:
            return {"ok": False, "error": "Missing pdf_path for Scholar PDF"}

        text_chunks: List[str] = []
        try:
            with pdfplumber.open(pdf_path) as pdf:
                for page in pdf.pages:
                    text = page.extract_text() or ""
                    text_chunks.append(text)
        except Exception as e:
            return {"ok": False, "error": f"Failed to read PDF: {e}"}

        full_text = "\n".join(text_chunks)
        metrics = {
            "citations":  int(next((w for w in full_text.split() if w.isdigit()), "0")),
            "h_index":  0,
        }
        if "h-index" in full_text.lower():
            try:
                idx = full_text.lower().split("h-index")[1].split()[0]
                metrics["h_index"] = int(''.join(ch for ch in idx if ch.isdigit()))
            except Exception:
                metrics["h_index"] = 0
        venues = [v for v in ["NeurIPS", "ICML", "ICLR", "CVPR", "ACL"] if v in full_text]
        summary = full_text[:1000]

        result = {"summary": summary, "metrics": metrics, "venues": venues}
        self._record(session_id, context, key="scholar_profile", value=result)
        return {"ok": True, "data": result}
