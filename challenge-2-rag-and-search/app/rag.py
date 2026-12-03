"""RAG (Retrieval-Augmented Generation) Index and Engine for Fictional Roman Emperors.

This module indexes and retrieves information from the fictional Roman Emperor data files:
- romulus_ii.txt (Flavius Romulus II, 476–493 AD)
- theodoricus_augustus.txt (Flavius Theodoricus Augustus, 493–526 AD)
- justinianus_minor.txt (Aurelius Justinianus Minor, 526–540 AD)
"""

from __future__ import annotations

import math
import os
import re
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


class FictionalEmperorRAG:
    """In-memory RAG system for querying fictional Roman Emperor historical records."""

    def __init__(self, data_dir: Optional[str | Path] = None):
        if data_dir is None:
            # Default to the workspace directory containing the txt files
            self.data_dir = Path(__file__).resolve().parent.parent
        else:
            self.data_dir = Path(data_dir).resolve()

        self.documents: List[Dict[str, Any]] = []
        self._load_and_index_documents()

    def _tokenize(self, text: str) -> List[str]:
        """Normalize and tokenize text into lowercase word tokens."""
        text = text.lower()
        # Remove punctuation and split on whitespace
        tokens = re.findall(r"\b[a-z0-9_]+\b", text)
        return tokens

    def _load_and_index_documents(self) -> None:
        """Scan directory and index all fictional emperor text files."""
        self.documents = []
        target_files = [
            "romulus_ii.txt",
            "theodoricus_augustus.txt",
            "justinianus_minor.txt",
        ]

        # Look in data_dir as well as data_dir/data if present
        candidate_paths = []
        for filename in target_files:
            p1 = self.data_dir / filename
            if p1.is_file():
                candidate_paths.append(p1)
            else:
                p2 = self.data_dir / "data" / filename
                if p2.is_file():
                    candidate_paths.append(p2)

        # Also discover any other .txt files in data_dir if target files not specifically found
        if not candidate_paths:
            candidate_paths = list(self.data_dir.glob("*.txt"))

        for file_path in candidate_paths:
            try:
                content = file_path.read_text(encoding="utf-8").strip()
                if not content:
                    continue

                lines = [line.strip() for line in content.split("\n") if line.strip()]
                header = lines[0] if lines else file_path.stem.replace("_", " ").title()
                body = " ".join(lines[1:]) if len(lines) > 1 else content

                # Extract years if available, e.g. (476–493 AD)
                reign_match = re.search(r"\(([^)]+)\)", header)
                reign_period = reign_match.group(1) if reign_match else "Unknown Reign"

                # Extract clean name
                name_clean = re.sub(r"\s*\([^)]*\)", "", header).strip()

                tokens = self._tokenize(content)
                token_freq: Dict[str, int] = {}
                for t in tokens:
                    token_freq[t] = token_freq.get(t, 0) + 1

                doc_entry = {
                    "id": file_path.stem,
                    "file_name": file_path.name,
                    "file_path": str(file_path),
                    "emperor_name": name_clean,
                    "reign_period": reign_period,
                    "header": header,
                    "content": content,
                    "body": body,
                    "tokens": tokens,
                    "token_freq": token_freq,
                    "length": len(tokens),
                }
                self.documents.append(doc_entry)
            except Exception as e:
                print(f"Warning: Failed to load {file_path}: {e}")

    def search(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Search for fictional emperor records matching the query using BM25-style scoring.

        Args:
            query: The search query (e.g. 'Romulus II', 'aqueducts', 'Colosseum', 'Ostrogoths').
            top_k: Number of top results to return.

        Returns:
            List of matching document entries sorted by relevance score.
        """
        if not self.documents or not query.strip():
            return []

        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []

        total_docs = len(self.documents)
        avg_doc_len = sum(d["length"] for d in self.documents) / max(total_docs, 1)

        # Calculate IDF for each query token
        doc_freq: Dict[str, int] = {}
        for token in set(query_tokens):
            doc_freq[token] = sum(1 for d in self.documents if token in d["token_freq"])

        scores: List[tuple[float, Dict[str, Any]]] = []

        k1 = 1.5
        b = 0.75

        for doc in self.documents:
            score = 0.0
            doc_len = doc["length"]
            # Exact name or keyword boost
            query_lower = query.lower()
            if doc["emperor_name"].lower() in query_lower or any(
                part.lower() in query_lower
                for part in doc["emperor_name"].split()
                if len(part) > 2
            ):
                score += 10.0

            for token in query_tokens:
                if token in doc["token_freq"]:
                    tf = doc["token_freq"][token]
                    df = doc_freq.get(token, 0)
                    idf = math.log((total_docs - df + 0.5) / (df + 0.5) + 1.0)
                    tf_component = (tf * (k1 + 1)) / (
                        tf + k1 * (1 - b + b * (doc_len / max(avg_doc_len, 1.0)))
                    )
                    score += idf * tf_component

            if score > 0:
                scores.append((score, doc))

        # Sort by descending score
        scores.sort(key=lambda x: x[0], reverse=True)

        results = []
        for score, doc in scores[:top_k]:
            results.append(
                {
                    "score": round(score, 4),
                    "emperor_name": doc["emperor_name"],
                    "reign_period": doc["reign_period"],
                    "source_file": doc["file_name"],
                    "content": doc["content"],
                    "body": doc["body"],
                }
            )

        # Fallback: if no score matched (e.g. broad general query), return top documents
        if not results:
            for doc in self.documents[:top_k]:
                results.append(
                    {
                        "score": 0.1,
                        "emperor_name": doc["emperor_name"],
                        "reign_period": doc["reign_period"],
                        "source_file": doc["file_name"],
                        "content": doc["content"],
                        "body": doc["body"],
                    }
                )

        return results

    def get_all_records(self) -> List[Dict[str, Any]]:
        """Return all indexed fictional emperor records."""
        return [
            {
                "emperor_name": doc["emperor_name"],
                "reign_period": doc["reign_period"],
                "source_file": doc["file_name"],
                "content": doc["content"],
            }
            for doc in self.documents
        ]

    def get_by_name(self, name: str) -> Optional[Dict[str, Any]]:
        """Lookup an emperor directly by name or alias."""
        clean_name = name.lower().strip()
        for doc in self.documents:
            if clean_name in doc["emperor_name"].lower() or clean_name in doc["id"].replace("_", " "):
                return {
                    "emperor_name": doc["emperor_name"],
                    "reign_period": doc["reign_period"],
                    "source_file": doc["file_name"],
                    "content": doc["content"],
                }
        return None
