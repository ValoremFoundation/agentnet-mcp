"""Run python -m agentnet_mcp.sdk.example from the repository root."""
import json
from agentnet_mcp.sdk import search, describe, document_review

print(json.dumps(dict(matches=search('invoice'),description=describe('document_extract'),
                      terms=document_review())))
