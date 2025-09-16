# Resume Reviewer Agent (Minimal, AgentCore-inspired)

A minimal yet modular Python project that demonstrates an agentic architecture inspired by AWS Bedrock AgentCore samples. It orchestrates tools that parse local PDFs (resume, LinkedIn, GitHub, Scholar, ArXiv) and maintains shared context across turns, with a human-in-the-loop fallback.

This is a lightweight scaffold intended for extension with Bedrock LLMs, AgentCore observability, identity, and memory patterns.

## Structure
```
resume_reviewer/
  context.py
  orchestrator.py
  tools/
    base.py
    linkedin_pdf_reader.py
    github_pdf_reader.py
    scholar_pdf_reader.py
    arxiv_pdf_reader.py
    human_in_loop.py
  main.py
  requirements.txt
```

## Install
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r resume_reviewer/requirements.txt
```

## Run
```bash
python -m resume_reviewer.main --query "analyze my GitHub" \
  --github /path/to/github_profile.pdf
```

Or a combined run:
```bash
python -m resume_reviewer.main --query "review my resume and linkedin" \
  --resume /path/to/resume.pdf \
  --linkedin /path/to/linkedin.pdf
```

## Notes & Extension Points
- Orchestrator uses simple rules; replace with Bedrock LLM routing and add observability per AgentCore samples (Gateway/Tools/Observability).
- Tools expect local PDFs only. Swap `pdfplumber` for another lightweight parser if needed.
- Context store is in-memory; replace with DynamoDB or vector store as in AgentCore Memory samples for long-term memory.
- Human-in-the-loop is a CLI input; replace with a UI or callback.
- Logging uses `rich` tables; integrate tracing spans/metrics per AgentCore Observability.
