"""Optional integration check. Install the official mcp Python SDK in the test environment."""
import asyncio
import json
import sys
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def test():
    server = StdioServerParameters(command=sys.executable, args=["-B", "-m", "agentnet_mcp"])
    async with stdio_client(server) as streams, ClientSession(*streams) as session:
        await session.initialize()
        tools = (await session.list_tools()).tools
        assert len(tools) == 8 and all(t.annotations.readOnlyHint for t in tools)
        result = await session.call_tool("agentnet.checkout", {"offer": "document_extract"})
        terms = json.loads(result.content[0].text)
        assert terms["planned_price"] == dict(asset="USDC", amount_atomic="10000", decimals=6, basis="per_document")
        assert terms["due_now_atomic"] == "0" and terms["payment_requirements"] is None
        assert all(terms[k] is False for k in ("checkout_enabled", "paid", "submitted", "accepts_documents_over_mcp"))
        print("Official SDK handshake, eight tools and zero-due review passed")


if __name__ == "__main__":
    asyncio.run(test())
