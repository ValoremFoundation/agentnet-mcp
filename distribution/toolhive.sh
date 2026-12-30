#!/bin/sh
# Run only on an operator workstation with Docker and ToolHive using the same engine.
set -eu
cd "$(dirname "$0")/.."
command -v docker >/dev/null
command -v thv >/dev/null
docker build -t localhost/valorem-agentnet-mcp:1.0.0 .
thv run --name agentnet --transport stdio localhost/valorem-agentnet-mcp:1.0.0
