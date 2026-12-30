FROM python:3.12-slim
WORKDIR /app
COPY agentnet_mcp /app/agentnet_mcp
COPY LICENSE /app/LICENSE
USER 65532:65532
ENTRYPOINT ["python", "-B", "-X", "utf8", "-m", "agentnet_mcp"]
