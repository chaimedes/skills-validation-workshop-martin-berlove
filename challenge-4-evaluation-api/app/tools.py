"""ADK Tools for Vanguard Scenic & Additive Policy & FAQ Q&A Agent."""

from __future__ import annotations

from typing import Any, Dict, Optional
from app.knowledge_base import PolicyKnowledgeBase

# Shared knowledge base instance
_kb = PolicyKnowledgeBase()


def search_company_knowledge_base(
    query: str, category: str = "", doc_type: str = ""
) -> Dict[str, Any]:
    """Search company policy (VSA-POL-2026-04) and FAQ documents for relevant guidelines.

    Args:
        query: The search inquiry, keywords, or question (e.g., 'rush order fees', 'accepted file formats', 'fire rating UL 94 V-0').
        category: Optional topic filter (e.g., 'Intellectual Property', 'Safety', 'Ordering & File Preparation').
        doc_type: Optional document type filter ('policy' or 'faq').

    Returns:
        A dictionary containing matched snippets, document sources, categories, and relevance scores.
    """
    results = _kb.search(
        query=query,
        category=category if category else None,
        doc_type=doc_type if doc_type else None,
        top_k=3,
    )

    if not results:
        return {
            "status": "not_found",
            "message": f"No policy or FAQ records found matching query: '{query}'",
            "count": 0,
            "results": [],
        }

    formatted_results = []
    for r in results:
        formatted_results.append({
            "source": r["source"],
            "doc_type": r["doc_type"],
            "title": r["title"],
            "category": r["category"],
            "content": r["content"],
            "score": r["score"],
        })

    return {
        "status": "success",
        "count": len(formatted_results),
        "results": formatted_results,
        "summary": "\n---\n".join([r["content"] for r in formatted_results]),
    }


def get_policy_section(section_identifier: str) -> Dict[str, Any]:
    """Retrieve an exact section from the formal Company Policy Document (VSA-POL-2026-04).

    Args:
        section_identifier: Section number ('1', '2', '3', '4', '5') or title keyword
            (e.g., 'Purpose', 'Intellectual Property', 'Safety', 'Rush Orders', 'Payment Terms').

    Returns:
        Structured dictionary containing the policy section title, rules, and full body text.
    """
    sec = _kb.get_section_by_id_or_title(section_identifier)
    if not sec:
        return {
            "status": "not_found",
            "message": f"Policy section '{section_identifier}' not found. Available sections: 1. Purpose, 2. Intellectual Property & Confidentiality, 3. Safety, Fire Rating & Structural Compliance, 4. Production Approvals, Revisions & Rush Orders, 5. Payment Terms, Cancellations & Shipping Risk.",
        }

    return {
        "status": "success",
        "source": sec["source"],
        "section_number": sec["section_number"],
        "title": sec["title"],
        "content": sec["content"],
    }


def get_faq_item(query: str) -> Dict[str, Any]:
    """Retrieve specific answers and guidelines from the Vanguard Scenic & Additive FAQ document.

    Args:
        query: Specific question or topic (e.g., 'maximum print size', 'file formats', 'finish levels', 'shipping', 'materials').

    Returns:
        Structured dictionary with matching FAQ question, category, and official answer.
    """
    faq = _kb.get_faq_by_question_or_topic(query)
    if not faq:
        return {
            "status": "not_found",
            "message": f"No FAQ item found for topic: '{query}'",
        }

    return {
        "status": "success",
        "source": faq["source"],
        "category": faq["category"],
        "question": faq["question"],
        "answer": faq["answer"],
        "content": faq["content"],
    }


def list_policy_categories() -> Dict[str, Any]:
    """List all available policy sections and FAQ categories in the company documentation.

    Returns:
        Dictionary containing lists of formal policy sections and FAQ categories.
    """
    cats = _kb.get_all_categories()
    return {
        "status": "success",
        "document_id": "VSA-POL-2026-04",
        "policy_sections": cats["policy_sections"],
        "faq_categories": cats["faq_categories"],
    }
