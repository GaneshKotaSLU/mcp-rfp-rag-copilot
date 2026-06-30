from __future__ import annotations

import json

from mcp.server.fastmcp import FastMCP

mcp = FastMCP("pricing-server", instructions="Pricing and discount policy tools.")

PRICING = {
    "SMB": {"base_price_usd": 18000, "max_discount_pct": 10},
    "MID_MARKET": {"base_price_usd": 52000, "max_discount_pct": 18},
    "ENTERPRISE": {"base_price_usd": 150000, "max_discount_pct": 25},
}


@mcp.tool()
def get_segment_pricing(segment: str) -> str:
    """Get list price and max discount policy by segment."""
    seg = segment.upper()
    if seg not in PRICING:
        return json.dumps({"error": f"Unknown segment '{segment}'"}, indent=2)
    return json.dumps({"segment": seg, **PRICING[seg]}, indent=2)


@mcp.tool()
def validate_discount(segment: str, requested_discount_pct: float) -> str:
    """Check if requested discount is inside policy."""
    seg = segment.upper()
    if seg not in PRICING:
        return json.dumps({"error": f"Unknown segment '{segment}'"}, indent=2)
    max_allowed = PRICING[seg]["max_discount_pct"]
    return json.dumps(
        {
            "segment": seg,
            "requested_discount_pct": requested_discount_pct,
            "max_allowed_discount_pct": max_allowed,
            "within_policy": requested_discount_pct <= max_allowed,
        },
        indent=2,
    )


if __name__ == "__main__":
    mcp.run()
