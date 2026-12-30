"""Exercise a separate MCP process over stdio with synthetic requests."""
import json
from pathlib import Path
import subprocess
import sys

root = Path(__file__).resolve().parent
msgs = []


def send(method, **params):
    msgs.append(dict(jsonrpc="2.0", id=len(msgs), method=method, params=params))


send("initialize", protocolVersion="2025-06-18", capabilities={}, clientInfo={"name": "test", "version": "1"})
send("notifications/initialized")
del msgs[-1]["id"]
send("tools/list")
send("tools/call", name="list_pilots")
prices = {"rfq-brief": 900, "supplier-shortlist": 2900, "quote-comparison": 4900}
for offer in prices:
    args = dict(offer=offer, need="Crane rental", location="Laredo", deadline="Friday")
    send("tools/call", name="prepare_request", arguments=args)
for changes in ({"offer": "unknown"}, {"need": " "}, {"pay": True}, {"location": "x"*121}):
    send("tools/call", name="prepare_request", arguments={**args, **changes})
send("tools/call", name="pay")
out = subprocess.run([sys.executable, str(root / "server.py")], check=True, timeout=10,
                     input="".join(json.dumps(m)+"\n" for m in msgs), text=True, capture_output=True)
rows = [json.loads(line) for line in out.stdout.splitlines()]
assert [r["id"] for r in rows] == [m["id"] for m in msgs if "id" in m]
assert rows[0]["result"]["protocolVersion"] == "2025-06-18"
assert [t["name"] for t in rows[1]["result"]["tools"]] == ["list_pilots", "prepare_request", "agentnet.checkout", "agentnet.discover", "agentnet.describe", "agentnet.price", "agentnet.provider.register", "agentnet.preview"]
data = json.loads(rows[2]["result"]["content"][0]["text"])
assert data["status"] == "request_only" and data["x402"] == {"enabled": False, "accepts": []}
assert len(data["offers"]) == 3
for row, reply in zip(data["offers"], rows[3:6]):
    result = json.loads(reply["result"]["content"][0]["text"])
    assert row["usd_cents"] == prices[row["id"]] == result["proposed_usd_cents"]
    assert row["id"] in result["draft"] and "Laredo" in result["draft"]
    assert not result["paid"] and not result["submitted"]
assert all(r["error"]["code"] == -32602 for r in rows[6:])
print("MCP stdio: 8 tools, 3 priced drafts, 5 invalid operations rejected")

import server
call = server.call
assert call("agentnet.discover", {})["total"] == 3
assert call("agentnet.provider.register", {})["submitted"] is False
ids = []
offset = 0
while offset is not None:
    page = call("agentnet.discover", {"query":"*", "offset":offset, "limit":20})
    for row in page["items"]:
        key = row["id"]
        ids.append(key)
        result = call("agentnet.describe", {"offer":key})
        assert result["operation"]["status"] == row["status"]
        assert call("agentnet.price", {"offer":key})["proposed_usd_cents"] == prices.get(key)
        if key in prices:
            assert not call("agentnet.preview", {**args,"offer":key})["submitted"]
    offset = page["next_offset"]
assert len(set(ids)) == len(ids) == 298
for name, payload in [("agentnet.discover", {"limit":21}), ("agentnet.purchase",{}), ("agentnet.price",{"offer":"invalid"})]:
    try:
        call(name,payload)
    except (KeyError,ValueError):
        continue
    raise AssertionError(name)
print("Discovery, prices, descriptions, previews, intake and refusal checks passed")

# Exercise the buyer view through stdio, including a closed checkout.
msgs.clear()
send('initialize', protocolVersion='2025-06-18', capabilities={}, clientInfo={'name':'checker','version':'1'})
send('notifications/initialized')
del msgs[-1]['id']
for query in ['invoice','factura','fatura','facture','rechnung','发票']:
    send('tools/call',name='agentnet.discover',arguments={'query':query,'limit':20})
for tool in ['describe','price','purchase','preview']:
    send('tools/call',name='agentnet.'+tool,arguments={'offer':'document_extract'})
out = subprocess.run([sys.executable,str(root/'server.py')],input=''.join(json.dumps(m)+'\n' for m in msgs),
                     text=True,capture_output=True,check=True,timeout=10)
answers = [json.loads(s) for s in out.stdout.splitlines()]
assert len(answers)==11
def body(reply):
    return json.loads(reply['result']['content'][0]['text'])
for reply in answers[1:7]:
    assert 'document_extract' in [r['id'] for r in body(reply)['items']]
for reply in answers[7:9]:
    item=body(reply)
    assert item['planned_price']=={'asset':'USDC','amount_atomic':'10000','decimals':6,'basis':'per_document'}
    assert item['payment_requirements'] is None and not item['checkout_available_here']
    assert item['preview']['accepts_documents_over_mcp'] is False
assert all('error' in reply for reply in answers[9:])
print('Document discovery in six languages, price review and disabled checkout passed')

msgs.clear()
send('initialize', protocolVersion='2025-06-18', capabilities={}, clientInfo={'name':'review','version':'1'})
send('notifications/initialized')
del msgs[-1]['id']
for args in [{'offer':'document_extract'}, {}, {'offer':'supplier_search'}, {'offer':'document_extract','pay':True}]:
    send('tools/call',name='agentnet.checkout',arguments=args)
out=subprocess.run([sys.executable,str(root/'server.py')],input=''.join(json.dumps(m)+'\n' for m in msgs),
                   text=True,capture_output=True,check=True,timeout=10)
replies=[json.loads(line) for line in out.stdout.splitlines()]
assert len(replies)==5
review=body(replies[1])
assert review['planned_price']['amount_atomic']=='10000' and review['due_now_atomic']=='0'
assert not review['checkout_enabled'] and not review['submitted'] and not review['paid']
assert review['payment_requirements'] is None and all('error' in r for r in replies[2:])
print('Single checkout review call and three rejection cases passed')
