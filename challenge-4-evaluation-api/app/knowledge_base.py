"""Knowledge Base parser and retrieval engine for Vanguard Scenic & Additive policies and FAQ."""

from __future__ import annotations

import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional


class PolicyKnowledgeBase:
    """Parses, indexes, and queries Vanguard Scenic & Additive company documents."""

    def __init__(self, data_dir: Optional[str] = None):
        if data_dir is None:
            # Check current working dir, challenge-4 directory, or relative to this file
            current_dir = Path(__file__).resolve().parent.parent
            if (current_dir / "policy.txt").exists():
                self.data_dir = current_dir
            elif Path("challenge-4-evaluation-api/policy.txt").exists():
                self.data_dir = Path("challenge-4-evaluation-api").resolve()
            elif Path("policy.txt").exists():
                self.data_dir = Path(".").resolve()
            else:
                self.data_dir = current_dir
        else:
            self.data_dir = Path(data_dir).resolve()

        self.policy_file = self.data_dir / "policy.txt"
        self.faq_file = self.data_dir / "faq.txt"

        self.policy_sections: List[Dict[str, Any]] = []
        self.faq_items: List[Dict[str, Any]] = []
        self.all_documents: List[Dict[str, Any]] = []

        self._load_and_index()

    def _load_and_index(self) -> None:
        """Parse and index policy.txt and faq.txt into searchable chunks."""
        self._parse_policy()
        self._parse_faq()
        self.all_documents = self.policy_sections + self.faq_items

    def _parse_policy(self) -> None:
        """Parse policy.txt into structured sections."""
        if not self.policy_file.exists():
            return

        text = self.policy_file.read_text(encoding="utf-8")
        raw_sections = re.split(r"\n(?=\d+\.\s+)", text)

        # Header metadata
        header = raw_sections[0].strip() if raw_sections else ""

        for sec_text in raw_sections[1:]:
            lines = [line.strip() for line in sec_text.strip().split("\n") if line.strip()]
            if not lines:
                continue

            title_line = lines[0]
            # Match number and title, e.g. "2. Intellectual Property & Confidentiality"
            match = re.match(r"^(\d+)\.\s+(.*)$", title_line)
            if match:
                sec_num = match.group(1)
                sec_title = match.group(2)
            else:
                sec_num = "Unknown"
                sec_title = title_line

            body = "\n\n".join(lines[1:])
            doc = {
                "id": f"policy_sec_{sec_num}",
                "source": "policy.txt",
                "doc_type": "policy",
                "category": sec_title,
                "section_number": sec_num,
                "title": sec_title,
                "content": f"Section {sec_num}: {sec_title}\n\n{body}",
                "raw_body": body,
                "header_meta": header,
            }
            self.policy_sections.append(doc)

    def _parse_faq(self) -> None:
        """Parse faq.txt into categorized Q&A items."""
        if not self.faq_file.exists():
            return

        text = self.faq_file.read_text(encoding="utf-8")
        lines = [line.strip() for line in text.split("\n")]

        current_category = "General"
        i = 0
        faq_idx = 1

        while i < len(lines):
            line = lines[i]
            if not line:
                i += 1
                continue

            # Detect main FAQ topic category headers (e.g. "Ordering & File Preparation")
            if (
                line in [
                    "Ordering & File Preparation",
                    "Materials & Finishing",
                    "Turnaround, Logistics & Confidentiality",
                ]
            ):
                current_category = line
                i += 1
                continue

            # Detect question ending with '?'
            if line.endswith("?"):
                question = line
                i += 1
                answer_parts = []
                while i < len(lines):
                    next_line = lines[i]
                    if (
                        next_line.endswith("?")
                        or next_line in [
                            "Ordering & File Preparation",
                            "Materials & Finishing",
                            "Turnaround, Logistics & Confidentiality",
                        ]
                    ):
                        break
                    if next_line:
                        answer_parts.append(next_line)
                    i += 1

                answer = "\n\n".join(answer_parts)
                doc = {
                    "id": f"faq_item_{faq_idx}",
                    "source": "faq.txt",
                    "doc_type": "faq",
                    "category": current_category,
                    "title": question,
                    "question": question,
                    "answer": answer,
                    "content": f"Category: {current_category}\nQuestion: {question}\n\nAnswer: {answer}",
                }
                self.faq_items.append(doc)
                faq_idx += 1
            else:
                i += 1

    def search(
        self, query: str, category: Optional[str] = None, doc_type: Optional[str] = None, top_k: int = 4
    ) -> List[Dict[str, Any]]:
        """Search across policies and FAQ items using TF-IDF / term-overlap ranking."""
        query_terms = set(re.findall(r"\w+", query.lower()))
        scored_results: List[tuple[float, Dict[str, Any]]] = []

        # Stopwords to filter out
        stopwords = {
            "what", "is", "the", "are", "do", "you", "a", "an", "and", "or", "in", "on", "for", "to", "of",
            "at", "by", "with", "from", "how", "can", "we", "our", "your", "does", "about",
        }
        filtered_terms = [t for t in query_terms if t not in stopwords] or list(query_terms)

        for doc in self.all_documents:
            if doc_type and doc["doc_type"] != doc_type:
                continue
            if category and category.lower() not in doc["category"].lower():
                continue

            content_lower = doc["content"].lower()
            title_lower = doc.get("title", "").lower()

            score = 0.0
            for term in filtered_terms:
                if term in title_lower:
                    score += 3.0  # Higher weight for title matches
                if term in content_lower:
                    # Count frequency
                    count = content_lower.count(term)
                    score += 1.0 + min(count * 0.5, 3.0)

            # Boost exact phrase match if query length is reasonable
            if len(query) > 4 and query.lower() in content_lower:
                score += 5.0

            if score > 0:
                scored_results.append((score, doc))

        # Sort by score descending
        scored_results.sort(key=lambda x: x[0], reverse=True)
        results = []
        for score, doc in scored_results[:top_k]:
            item = dict(doc)
            item["score"] = round(score, 2)
            results.append(item)

        return results

    def get_section_by_id_or_title(self, identifier: str) -> Optional[Dict[str, Any]]:
        """Lookup policy section by number, ID or title keyword."""
        ident_lower = identifier.lower().strip()
        for sec in self.policy_sections:
            if (
                sec["id"].lower() == ident_lower
                or sec["section_number"].lower() == ident_lower
                or sec["title"].lower() == ident_lower
                or ident_lower in sec["title"].lower()
            ):
                return dict(sec)
        return None

    def get_faq_by_question_or_topic(self, topic_or_question: str) -> Optional[Dict[str, Any]]:
        """Lookup FAQ item by question or topic keyword."""
        query_lower = topic_or_question.lower().strip()
        for item in self.faq_items:
            if query_lower in item["question"].lower() or query_lower in item["category"].lower():
                return dict(item)
        # Fall back to best search result in FAQ
        results = self.search(topic_or_question, doc_type="faq", top_k=1)
        return results[0] if results else None

    def get_all_categories(self) -> Dict[str, List[str]]:
        """List all available policy sections and FAQ categories."""
        policy_cats = [f"Section {s['section_number']}: {s['title']}" for s in self.policy_sections]
        faq_cats = list(dict.fromkeys(item["category"] for item in self.faq_items))
        return {
            "policy_sections": policy_cats,
            "faq_categories": faq_cats,
        }
