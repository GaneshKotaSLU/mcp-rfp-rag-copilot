from __future__ import annotations

import uuid
from datetime import UTC, datetime

from rfp_rag_copilot.agent.evaluator import evaluate_response
from rfp_rag_copilot.mcp_client.client import MCPClient
from rfp_rag_copilot.models import Citation, RFPRequest, RFPResponse


class RFPCopilot:
    def __init__(self) -> None:
        self.client = MCPClient()

    async def initialize(self) -> list[str]:
        return await self.client.connect()

    async def answer_rfp(self, req: RFPRequest) -> dict:
        retrieval = await self.client.call_tool(
            "knowledge_server__search_knowledge", {"query": req.question, "top_k": 3}
        )
        pricing = await self.client.call_tool(
            "pricing_server__validate_discount",
            {
                "segment": req.customer_segment,
                "requested_discount_pct": req.requested_discount_pct,
            },
        )
        approval = await self.client.call_tool(
            "approval_server__check_approval_required",
            {
                "question": req.question,
                "requested_discount_pct": req.requested_discount_pct,
                "within_policy": pricing.get("within_policy", False),
            },
        )

        citations: list[Citation] = []
        evidence_lines: list[str] = []
        for item in retrieval.get("results", []):
            citations.append(
                Citation(doc_id=item["doc_id"], title=item["title"], score=float(item["score"]))
            )
            evidence_lines.append(f"[DOC:{item['doc_id']}] {item['title']}")

        approval_required = bool(approval.get("approval_required", False))
        reason = "; ".join(approval.get("reasons", []))

        answer = (
            f"For {req.customer_name}, here is the grounded response:\n"
            f"- Policy and capability summary is based on retrieved documents.\n"
            f"- Requested discount {req.requested_discount_pct:.1f}% is "
            f"{'within' if pricing.get('within_policy') else 'outside'} "
            f"policy for {req.customer_segment}.\n"
            f"- Approval status: {'REQUIRED' if approval_required else 'NOT REQUIRED'}.\n\n"
            "Evidence:\n"
            + "\n".join(evidence_lines)
        )

        response = RFPResponse(
            response_id=f"RFP-{uuid.uuid4().hex[:8].upper()}",
            created_at=datetime.now(UTC),
            answer=answer,
            citations=citations,
            approval_required=approval_required,
            approval_reason=reason,
        )
        eval_report = evaluate_response(response)

        approval_ticket = None
        if approval_required:
            approval_ticket = await self.client.call_tool(
                "approval_server__create_approval_request",
                {
                    "customer_name": req.customer_name,
                    "reason": reason or "Commercial or legal exception",
                    "owner": "deal-desk",
                },
            )

        return {
            "response": response.model_dump(mode="json"),
            "evaluation": eval_report,
            "approval_ticket": approval_ticket,
            "tools_used": [
                "knowledge_server__search_knowledge",
                "pricing_server__validate_discount",
                "approval_server__check_approval_required",
            ],
        }

    async def shutdown(self) -> None:
        await self.client.disconnect()
