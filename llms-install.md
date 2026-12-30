# AgentNet MCP installation

Use Git, Python 3.10+ and a fresh checkout. No keys, wallet, model or Python dependencies are needed for the server. Use a separate test profile if an entry named agentnet already exists.

```sh
git clone https://github.com/ValoremFoundation/agentnet-mcp.git
cd agentnet-mcp
python3 -B agentnet_mcp/pilots/check.py
```

For Cline CLI 3.0.77 on Linux or macOS, run this from the repository root in a shell with Python 3 on PATH.

```sh
cline mcp install --yes --json agentnet -- "$(command -v python3)" -B -X utf8 "$PWD/agentnet_mcp/pilots/server.py"
```

On Windows with Python 3.12, use PowerShell from the repository root.

```powershell
py -3.12 -B agentnet_mcp/pilots/check.py
$ScriptPath = (Resolve-Path .\agentnet_mcp\pilots\server.py).Path
cline mcp install --yes --json agentnet -- py -3.12 -B -X utf8 "$ScriptPath"
```

Expect installed status with stdio transport. For the Cline extension or Cursor, merge the README configuration into the client's MCP settings with absolute paths. Preserve existing entries. Cursor Agent CLI users can verify with `agent mcp list` and `agent mcp list-tools agentnet`.

Check for eight tools. Search for invoice with agentnet.discover and review document_extract with agentnet.checkout. Expect a planned 0.01 USDC, zero due and checkout disabled. Stop if those terms differ. Use synthetic inputs only. No paid execution or document upload is supported.

## Directory installs using mcp.json

The manifest expects `valorem-agentnet-mcp` on the client PATH. From the cloned repository root run `python3 -m pip install .` in a clean virtual environment. Start the client from that environment or replace the command in your local configuration with the absolute path to the installed executable. Do not install a similarly named package by searching a package index. Use only one configuration for AgentNet.
