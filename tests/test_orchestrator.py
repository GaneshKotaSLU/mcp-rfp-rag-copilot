import pytest

from rfp_rag_copilot.agent.orchestrator import RFPCopilot
from rfp_rag_copilot.models import RFPRequest


@pytest.mark.asyncio
async def test_orchestrator_returns_grounded_response() -> None:
    copilot = RFPCopilot()
    await copilot.initialize()

    try:
        result = await copilot.answer_rfp(
            RFPRequest(
                question="Do you support GDPR and can we get 30 percent discount?",
                customer_name="Acme",
                customer_segment="ENTERPRISE",
                requested_discount_pct=30,
            )
        )
        response = result["response"]
        assert "Evidence:" in response["answer"]
        assert len(response["citations"]) >= 1
        assert result["evaluation"]["passed"] is True
        assert response["approval_required"] is True
    finally:
        await copilot.shutdown()
