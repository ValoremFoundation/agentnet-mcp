# AgentNet MCP

Search business services, prepare a sourcing request and inspect invoice extraction terms in a local MCP client. AgentNet is building a marketplace where people and agents can request work and providers can offer services. This connector is a free, offline guide to the [AgentNet project](https://github.com/ValoremFoundation/agentnet).

[Client setup](distribution/README.md) · [All eight tools](#try-it) · [AgentNet site documentation](https://github.com/ValoremFoundation/agentnet-site/tree/main/docs)

## Installation

Use Python 3.10+ and Git. No API key or runtime dependencies. From a terminal:

```sh
git clone https://github.com/ValoremFoundation/agentnet-mcp.git
cd agentnet-mcp
python3 -B agentnet_mcp/pilots/check.py
python3 -B -X utf8 -m agentnet_mcp
```

On Windows replace `python3` with `py -3.12`. The final command waits for newline-delimited JSON-RPC on stdin. Use Ctrl+C to exit. To configure a stdio client, substitute **absolute** paths to your Python executable and the cloned script. Use forward slashes on Windows.

```json
{
  "mcpServers": {
    "agentnet": {
      "command": "/absolute/path/to/python3",
      "args": ["-B", "-X", "utf8", "/absolute/path/to/agentnet-mcp/agentnet_mcp/pilots/server.py"]
    }
  }
}
```

Alternatively, run `python3 -m pip install .` in a clean virtual environment and point the client at the resulting `valorem-agentnet-mcp` executable with no arguments. For Docker, build from this directory with `docker build -t agentnet-mcp .` and run `docker run --rm -i --network none --read-only agentnet-mcp`.

## Try it

Ask your assistant to search for invoice services and review the proposed price without submitting anything. Use synthetic examples only. The server supports MCP 2025-06-18 over stdio.

| Tool | Input and result |
|---|---|
| agentnet.discover | `{"query":"invoice"}` searches the roadmap. Use `*` and follow next_offset for all 298 entries. |
| agentnet.describe | `{"offer":"document_extract"}` returns status and fields. |
| agentnet.price | Same input returns proposed terms. |
| agentnet.checkout | Same input reviews the proposed 0.01 USDC per document. Due now is zero. |
| list_pilots | `{}` lists three sourcing options and proposed fees. |
| prepare_request | `{"offer":"rfq-brief","need":"Crane","location":"Laredo","deadline":"Friday"}` drafts a request. |
| agentnet.preview | Alias of prepare_request. |
| agentnet.provider.register | `{}` returns a checklist and link only. |

## Privacy and limits

The server reads bundled public data, returns results to your client and makes no network requests. Your host may log prompts or send them to its model provider. Never include confidential documents, secrets or payment details. The connector does not upload files, sign, settle, register accounts, contact suppliers or perform paid extraction. Roadmap entries do not establish availability. The hosted service is separate.

## Development

Run `python3 -m agentnet_mcp.sdk.example` or `node agentnet_mcp/sdk/example.mjs` from the checkout. Run `node agentnet_mcp/sdk/test.mjs` to compare the two clients (Node 20+). The snapshot comes from [AgentNet a28b7d97](https://github.com/ValoremFoundation/agentnet/tree/a28b7d97a12f509ea4cc2ea6ee1fea706a3ffb36) with package-relative imports and a console entry point. Recheck terms and tests before updating it.

[MIT](LICENSE) covers this connector and its bundled examples and public snapshot. No trademark rights, hosted service rights or rights to other repositories are granted.

<!-- mcp-name: io.github.ValoremFoundation/agentnet-mcp -->
