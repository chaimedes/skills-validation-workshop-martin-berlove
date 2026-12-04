"""RAG (Retrieval-Augmented Generation) Engine for Alaska Department of Snow & Ice Policies.

Loads, indexes, and retrieves official policy and SOP documents from the Department's knowledge base.
Provides grounded document chunks with document IDs, section titles, and citation metadata.
"""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, List, Optional


@dataclass
class PolicyChunk:
    """Represents an indexed section or paragraph of a policy document."""

    doc_id: str
    doc_title: str
    section: str
    content: str
    keywords: List[str]
    file_path: str


class DepartmentPolicyRAGEngine:
    """In-memory grounded RAG engine for Department of Snow policies and SOPs."""

    def __init__(self, policy_dir: Optional[str] = None):
        if policy_dir is None:
            base_dir = Path(__file__).parent.parent
            policy_dir = str(base_dir / "data" / "policies")
        self.policy_dir = Path(policy_dir)
        self.chunks: List[PolicyChunk] = []
        self._load_and_index_documents()

    def _load_and_index_documents(self) -> None:
        """Scan policy directory and index document sections."""
        if not self.policy_dir.exists():
            return

        for file_path in self.policy_dir.glob("*.txt"):
            try:
                text = file_path.read_text(encoding="utf-8")
                self._index_file_content(file_path.name, text, str(file_path))
            except Exception as e:
                print(f"Warning: Failed to load policy file {file_path}: {e}")

    def _index_file_content(self, filename: str, text: str, full_path: str) -> None:
        """Parse structured text sections and extract metadata."""
        lines = text.strip().split("\n")
        doc_id = "AKDOT-DOC"
        doc_title = filename.replace(".txt", "").replace("_", " ").title()

        # Extract Document ID if present
        for line in lines[:10]:
            if "Document ID:" in line:
                doc_id = line.split("Document ID:")[1].strip()
            elif "ALASKA DEPARTMENT OF TRANSPORTATION" in line:
                doc_title = line.strip()

        # Split on Section headers or horizontal rules
        sections = re.split(r"\n(?=(?:SECTION|\d+\.\d+|---))", text)
        for sec in sections:
            sec_clean = sec.strip()
            if not sec_clean or len(sec_clean) < 30:
                continue

            # Extract section title/header
            sec_header = "General Policy"
            first_line = sec_clean.split("\n")[0].strip()
            if first_line.startswith("SECTION") or re.match(r"^\d+\.\d+", first_line):
                sec_header = first_line

            # Extract keyword tokens
            tokens = re.findall(r"\b[A-Za-z0-9_-]{3,}\b", sec_clean.lower())
            unique_keywords = list(set(tokens))

            chunk = PolicyChunk(
                doc_id=doc_id,
                doc_title=doc_title,
                section=sec_header,
                content=sec_clean,
                keywords=unique_keywords,
                file_path=full_path,
            )
            self.chunks.append(chunk)

    def retrieve(self, query: str, top_k: int = 4) -> List[Dict[str, Any]]:
        """Retrieve most relevant policy chunks for a given query."""
        if not self.chunks:
            self._load_and_index_documents()

        query_tokens = re.findall(r"\b[A-Za-z0-9_-]{3,}\b", query.lower())
        if not query_tokens:
            return []

        scored_chunks: List[tuple[float, PolicyChunk]] = []

        for chunk in self.chunks:
            score = 0.0
            content_lower = chunk.content.lower()
            section_lower = chunk.section.lower()

            # Exact phrase matches
            if query.lower() in content_lower:
                score += 5.0

            for token in query_tokens:
                # Header matches receive high weight
                if token in section_lower:
                    score += 3.0
                # Keyword matches
                if token in chunk.keywords:
                    # Term frequency in chunk
                    tf = content_lower.count(token)
                    score += 1.0 + min(tf * 0.2, 2.0)

            # Bonus for specific operational terms
            priority_terms = ["priority", "level", "temperature", "brine", "sand", "aggregate", "pass", "closure", "avalanche", "chain", "shift", "escalation", "code", "orange", "red", "yellow", "green"]
            for pt in priority_terms:
                if pt in query_tokens and pt in content_lower:
                    score += 0.5

            if score > 0.0:
                scored_chunks.append((score, chunk))

        # Sort descending by score
        scored_chunks.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, chunk in scored_chunks[:top_k]:
            results.append({
                "doc_id": chunk.doc_id,
                "doc_title": chunk.doc_title,
                "section": chunk.section,
                "score": round(score, 3),
                "content": chunk.content,
                "citation": f"{chunk.doc_id} ({chunk.section})",
            })

        return results


# Global singleton instance for quick tool retrieval
_global_rag_engine: Optional[DepartmentPolicyRAGEngine] = None


def get_policy_rag_engine() -> DepartmentPolicyRAGEngine:
    """Get or initialize the global policy RAG engine."""
    global _global_rag_engine
    if _global_rag_engine is None:
        _global_rag_engine = DepartmentPolicyRAGEngine()
    return _global_rag_engine
