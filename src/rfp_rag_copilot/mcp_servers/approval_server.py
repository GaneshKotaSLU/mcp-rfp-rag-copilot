from __future__ import annotations

import json
import uuid
from datetime import UTC, datetime

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("approval-server", instructions="Approval workflow policy tools.")


@mcp.tool()
def check_approval_required(
    question: str,
    requested_discount_pct: float,
    within_policy: bool,
) -> str:
    """Return whether legal or commercial approval is needed."""
    legal_keywords = ["gdpr", "pii", "hipaa", "data residency", "encryption"]
    legal_risk = any(k in question.lower() for k in legal_keywords)

    reasons = []
    if legal_risk:
        reasons.append("Legal/security-sensitive scope in question")
    if not within_policy:
        reasons.append("Requested discount exceeds approved policy")

    return json.dumps(
        {
            "approval_required": bool(reasons),
            "reasons": reasons or ["No approval needed"],
            "requested_discount_pct": requested_discount_pct,
        },
        indent=2,
    )


@mcp.tool()
def create_approval_request(customer_name: str, reason: str, owner: str = "deal-desk") -> str:
    """Create a simulated approval request id."""
    request = {
        "approval_id": f"APR-{uuid.uuid4().hex[:8].upper()}",
        "customer_name": customer_name,
        "reason": reason,
        "owner": owner,
        "status": "PENDING",
        "created_at": datetime.now(UTC).isoformat(),
    }
    return json.dumps(request, indent=2)


if __name__ == "__main__":
    mcp.run()
