from __future__ import annotations

from rfp_rag_copilot.models import RFPResponse


def evaluate_response(resp: RFPResponse) -> dict:
    checks = {
        "has_answer": len(resp.answer.strip()) > 20,
        "has_citations": len(resp.citations) > 0,
        "citations_scored": all(c.score > 0 for c in resp.citations),
    }
    return {"passed": all(checks.values()), "checks": checks}
