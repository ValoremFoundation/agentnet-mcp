# Choose one client

Use the [installation guide](../README.md#installation) first. Gemini needs Python 3.10+ on PATH as `python3`. For the other desktop clients install this checkout using `python3 -m pip install .` in a clean virtual environment and launch your client with that environment active. The command `valorem-agentnet-mcp` must resolve to that installation. Use an absolute executable path if needed. Avoid duplicate configurations and review what the client proposes to run.

| Client | Setup |
|---|---|
| Gemini CLI | Run `gemini extensions install https://github.com/ValoremFoundation/agentnet-mcp` and check `gemini mcp list`. |
| GitHub Copilot CLI | Run `copilot plugin install ValoremFoundation/agentnet-mcp`, then `copilot plugin list`. This is a direct install from source. |
| Goose | Merge the agentnet entry in [goose.yaml](goose.yaml) under extensions in your config.yaml. Or open the [Goose installer](goose://extension?cmd=valorem-agentnet-mcp&id=agentnet&name=AgentNet&description=Local%20service%20review) if your client supports that link. Review the executable before accepting. |
| Continue | Copy [continue.yaml](continue.yaml) to `.continue/mcpServers/agentnet.yaml` in your workspace and select Agent mode. |
| VS Code | Merge the servers entry from [vscode.json](vscode.json) into `.vscode/mcp.json`. Start it from MCP: List Servers. |
| ToolHive | Inspect [toolhive.sh](toolhive.sh). With Docker and ToolHive using the same local engine, run `sh distribution/toolhive.sh` from the repo. Check `thv list` and stop with `thv stop agentnet`. This builds a local image. No public image pull for AgentNet is required. |
| LobeHub | Use the stdio command above for a local client. The [owner manifest](../lhm.plugin.json) describes the eight local tools. Only the verified repository owner should publish it. |

## Verify

Ask for invoice discovery followed by a review of document_extract. Expect eight read-only tools, zero due and no payment instructions. No document or wallet is needed. If a client offers a payment or a remote endpoint, stop and check the server identity.

For maintainers, run `python3 -B distribution/check.py` with PyYAML in the test environment and the installed command on PATH. This verifies launch configurations and protocol responses independently of client UI installation. The [PulseMCP catalog](https://github.com/ValoremFoundation/agentnet-site/blob/main/.well-known/ai-catalog.json) is served by the website after deployment.
