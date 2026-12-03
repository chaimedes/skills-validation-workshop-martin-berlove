"""Tools for querying Fictional and Real Roman Emperors.

This module provides RAG-backed tools for retrieving information about realistic
fictional Roman Emperors from local archive files.
"""

from __future__ import annotations

from typing import Any, Dict, List
from app.rag import FictionalEmperorRAG

# Initialize singleton RAG instance
_rag_instance = FictionalEmperorRAG()


def retrieve_fictional_emperors_rag(query: str) -> Dict[str, Any]:
    """Retrieves historical records for fictional or alternate Roman Emperors using RAG.

    Queries the local archive of realistic fictional Roman emperors (e.g., Flavius Romulus II,
    Flavius Theodoricus Augustus, Aurelius Justinianus Minor) to retrieve their biography,
    reign dates, political context, achievements, and historical fate.

    Args:
        query: Search keywords or question regarding fictional Roman emperors, events, or artifacts.

    Returns:
        A dictionary containing the search status, retrieved document records, and context summary.
    """
    results = _rag_instance.search(query=query, top_k=3)

    if not results:
        return {
            "status": "not_found",
            "query": query,
            "message": "No matching fictional Roman Emperor records found.",
            "results": [],
        }

    formatted_context = []
    for r in results:
        formatted_context.append(
            f"Emperor: {r['emperor_name']} (Reign: {r['reign_period']})\n"
            f"Source File: {r['source_file']}\n"
            f"Record:\n{r['content']}"
        )

    return {
        "status": "success",
        "query": query,
        "count": len(results),
        "results": results,
        "context_summary": "\n\n---\n\n".join(formatted_context),
    }


def list_all_fictional_emperors() -> Dict[str, Any]:
    """Lists all available fictional Roman Emperors indexed in the local archive.

    Returns:
        A dictionary containing the roster of all fictional Roman Emperors in the local archive.
    """
    records = _rag_instance.get_all_records()
    return {
        "status": "success",
        "count": len(records),
        "emperors": [
            {
                "name": r["emperor_name"],
                "reign": r["reign_period"],
                "source": r["source_file"],
            }
            for r in records
        ],
        "records": records,
    }


def get_fictional_emperor_details(emperor_name: str) -> Dict[str, Any]:
    """Retrieves full biographical details for a specific fictional Roman Emperor by name.

    Args:
        emperor_name: The name or part of the name of the fictional emperor (e.g., 'Romulus II', 'Theodoricus', 'Justinianus Minor').

    Returns:
        A dictionary with the emperor's complete archival record if found.
    """
    record = _rag_instance.get_by_name(emperor_name)
    if not record:
        return {
            "status": "not_found",
            "emperor_name": emperor_name,
            "message": f"No fictional emperor matching '{emperor_name}' found in local archives.",
        }

    return {
        "status": "success",
        "emperor_name": record["emperor_name"],
        "reign_period": record["reign_period"],
        "source_file": record["source_file"],
        "content": record["content"],
    }
