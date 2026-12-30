"""Offline AgentNet client. Only searches and read-only metadata are accepted."""
import json
import subprocess
import sys
from agentnet_mcp.review_checkout import VERSION, SERVER, require, review


def _read(tool, args):
    requests = [
        {"id": 1, "method":"initialize","params":{"protocolVersion":VERSION,
         "capabilities":{},"clientInfo":{"name":"agentnet-python","version":"1"}}},
        {"method":"notifications/initialized"},
        {"id":2,"method":"tools/list","params":{}},
        {"id":3,"method":"tools/call","params":{"name":tool,"arguments":args}},
    ]
    payload = ''.join(json.dumps(dict(jsonrpc="2.0", **r))+"\n" for r in requests)
    proc = subprocess.run([sys.executable,'-B','-X','utf8',str(SERVER)],input=payload,
                          capture_output=True,encoding='utf-8',timeout=10,check=True)
    rows = [json.loads(line) for line in proc.stdout.splitlines()]
    require(len(rows)==3 and all(row.get("id")==i and row.get("jsonrpc")=="2.0"
            and 'result' in row and 'error' not in row for i,row in enumerate(rows,1)), "Invalid response")
    init, listing, result = [row["result"] for row in rows]
    require(init["protocolVersion"]==VERSION, "Unexpected version")
    match = [t for t in listing["tools"] if t["name"]==tool]
    require(len(match)==1 and match[0]["annotations"]["readOnlyHint"] is True, "Check tool scope")
    require(not result.get("isError") and len(result["content"])==1 and
            result["content"][0]["type"]=="text", "Invalid content")
    return json.loads(result["content"][0]["text"])


def search(query, *, offset=0, limit=5):
    require(type(query) is str and 0<len(query.strip())<=100 and type(offset) is int
            and 0<=offset<=298 and type(limit) is int and 1<=limit<=20, "Check search and page bounds")
    return _read('agentnet.discover',dict(query=query,offset=offset,limit=limit))


def describe(offer):
    require(type(offer) is str and 0<len(offer)<=100, "Check offer ID")
    data = _read("agentnet.describe",dict(offer=offer))
    op = data["operation"]
    require(data["id"]==op["id"]==offer and op["payable"] is False and op["live"] is False
            and data["checkout_available_here"] is False, "Review changed terms")
    return data


def document_review():
    return review("invoice")
