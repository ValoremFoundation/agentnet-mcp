"""Inspect the local MCP checkout without sending documents or signing a payment."""
import argparse
from contextlib import contextmanager
from threading import Timer
import json
from pathlib import Path
import subprocess
import sys

SERVER = Path(__file__).resolve().parent / "pilots/server.py"
PRICE = {"asset": "USDC", "amount_atomic": "10000", "decimals": 6, "basis": "per_document"}
VERSION = "2025-06-18"
ALLOWED = ("agentnet.discover", "agentnet.describe", "agentnet.price", "agentnet.checkout")


def require(condition, message):
    if not condition:
        raise ValueError(message)


def discover(rpc, query):
    """Select by the advertised checkout schema, never by search rank."""
    require(0 < len(query.strip()) <= 100, "Use a short public search term")
    listing = rpc("tools/list", {})
    tools = {tool["name"]: tool for tool in listing["tools"]}
    require(not listing.get("nextCursor") and len(tools) == len(listing["tools"]),
            "Expected one unambiguous local tool list")
    for name in ALLOWED:
        require(tools[name]["annotations"]["readOnlyHint"] is True, "Expected read-only tools")
    offers = tools["agentnet.checkout"]["inputSchema"]["properties"]["offer"]["enum"]
    require(offers == ["document_extract"], "Review changed checkout scope")
    offset = 0
    for _ in range(20):
        page = call(rpc, "agentnet.discover", {"query": query, "offset": offset, "limit": 20})
        for item in page["items"]:
            if item["id"] in offers:
                return item
        cursor = page["next_offset"]
        if cursor is None:
            raise ValueError("No document offer in these results. Try invoice.")
        require(type(cursor) is int and cursor > offset, "Invalid discovery cursor")
        offset = cursor
    raise ValueError("Search too broad. Try invoice.")


def call(rpc, name, arguments):
    result = rpc("tools/call", {"name": name, "arguments": arguments})
    require(not result.get("isError") and len(result["content"]) == 1, "Unexpected tool result")
    block = result["content"][0]
    require(block["type"] == "text", "Expected JSON text")
    return json.loads(block["text"])


def compare(item, description, price, checkout):
    operation = description["operation"]
    for view in (description, price, checkout, operation):
        require(view["id"] == item["id"] and view["status"] == item["status"],
                "Inconsistent offer or status")
    require(operation["live"] is False and operation["payable"] is False,
            "Review the changed release before proceeding")
    for view in (description, price):
        require(view["planned_price"] == PRICE and view["checkout_available_here"] is False
                and view["payment_requirements"] is None, "Inconsistent checkout terms")
    preview = description["preview"]
    require(preview == price["preview"] and preview["charge"] == 0
            and preview["accepts_documents_over_mcp"] is False, "Unexpected preview terms")


@contextmanager
def local_server():
    with subprocess.Popen([sys.executable, str(SERVER)], stdin=subprocess.PIPE,
                          stdout=subprocess.PIPE, text=True, encoding="utf8") as server:
        deadline = Timer(10, server.kill)
        deadline.start()
        try:
            yield server
        finally:
            deadline.cancel()
            server.stdin.close()
            try:
                server.wait(timeout=1)
            except subprocess.TimeoutExpired:
                server.kill()
                raise ValueError("Local server did not exit")
    require(server.returncode == 0, "Local server failed")


def review(query=None):
    with local_server() as server:
        sequence = 0

        def rpc(method, params):
            nonlocal sequence
            sequence += 1
            msg = {"jsonrpc": "2.0", "id": sequence, "method": method, "params": params}
            print(json.dumps(msg), file=server.stdin, flush=True)
            reply = json.loads(server.stdout.readline())
            require(reply.get("id") == sequence and reply.get("jsonrpc") == "2.0"
                    and "error" not in reply, "Unexpected MCP response")
            return reply["result"]

        init = rpc("initialize", {"protocolVersion": VERSION, "capabilities": {},
                                 "clientInfo": {"name": "first-cent-review", "version": "1"}})
        require(init["protocolVersion"] == VERSION, "Unexpected MCP version")
        print('{"jsonrpc":"2.0","method":"notifications/initialized"}', file=server.stdin, flush=True)
        if query is None:
            args = {"offer": "document_extract"}
        else:
            item = discover(rpc, query)
            args = {"offer": item["id"]}
            description = call(rpc, "agentnet.describe", args)
            price = call(rpc, "agentnet.price", args)
        result = call(rpc, "agentnet.checkout", args)
        require(result["id"] == "document_extract" and result["mode"] == "review_only"
                and result["planned_price"] == PRICE and result["due_now_atomic"] == "0"
                and result["payment_requirements"] is None
                and all(result[k] is False for k in ("checkout_enabled", "submitted", "paid",
                                                      "accepts_documents_over_mcp")),
                "Unexpected terms. Inspect the release before proceeding.")
        if query is not None:
            compare(item, description, price, result)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--discover", metavar="TERM", help="Find and cross-check the offer first")
    args = parser.parse_args()
    try:
        print(json.dumps(review(args.discover), indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, f"Review stopped. {exc}\n")
