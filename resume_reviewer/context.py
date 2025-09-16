"""
Context management for the resume reviewer agent.

This module provides a lightweight in-memory context store inspired by the
AgentCore memory samples. It supports:
- Multi-turn state across a session
- Shared structured data between tools
- Incremental additions (e.g., when new PDFs are added later)

Extension points:
- Replace InMemoryContextStore with a persistent store (DynamoDB/Redis),
  following patterns from AgentCore memory samples (short/long-term memory).
- Add vector recall for long PDFs or embeddings-based retrieval.
"""
from __future__ import annotations
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import uuid
import time


@dataclass
class ContextItem:
    key: str
    value: Any
    source: str
    ts: float = field(default_factory=lambda: time.time())


class InMemoryContextStore:
    """Simple in-memory context, keyed by session_id.

    Mimics AgentCore sample patterns: structured records with metadata, append-only.
    """

    def __init__(self) -> None:
        self._store: Dict[str, List[ContextItem]] = {}

    def create_session(self) -> str:
        session_id = str(uuid.uuid4())
        self._store[session_id] = []
        return session_id

    def add(self, session_id: str, item: ContextItem) -> None:
        if session_id not in self._store:
            self._store[session_id] = []
        self._store[session_id].append(item)

    def get_all(self, session_id: str) -> List[ContextItem]:
        return list(self._store.get(session_id, []))

    def get(self, session_id: str, key: str) -> Optional[Any]:
        for item in reversed(self._store.get(session_id, [])):
            if item.key == key:
                return item.value
        return None

    def as_dict(self, session_id: str) -> Dict[str, Any]:
        result: Dict[str, Any] = {}
        for item in self._store.get(session_id, []):
            result[item.key] = item.value
        return result


DEFAULT_CONTEXT = InMemoryContextStore()
