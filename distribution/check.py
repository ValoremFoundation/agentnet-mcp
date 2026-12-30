"""Smoke-test the portable launchers with an installed local console script. Requires PyYAML."""
from pathlib import Path
import json
import subprocess
import tempfile
import yaml

root = Path(__file__).resolve().parents[1]
def read(name):
    return yaml.safe_load((root / name).read_text(encoding='utf-8'))

servers = [read(name)['mcpServers']['agentnet'] for name in ('gemini-extension.json','mcp.json')]
servers += [read('distribution/continue.yaml')['mcpServers'][0],
            read('distribution/vscode.json')['servers']['agentnet']]
goose = read('distribution/goose.yaml')['extensions']['agentnet']
servers.append(dict(command=goose['cmd'], args=goose['args']))
requests = [('initialize',dict(protocolVersion='2025-06-18', capabilities={}, clientInfo=dict(name='smoke',version='1'))),
            ('notifications/initialized',{}),('tools/list',{}),
            ('tools/call',dict(name='agentnet.checkout',arguments=dict(offer='document_extract')))]
data = ''.join(json.dumps(dict(jsonrpc='2.0', method=method, params=params,
               **({} if i == 1 else {'id':i})))+'\n' for i,(method,params) in enumerate(requests))
with tempfile.TemporaryDirectory() as cwd:
    for server in servers:
        args = [a.replace('${extensionPath}',str(root)) for a in server['args']]
        lines = subprocess.check_output([server['command'],*args],input=data,text=True,cwd=cwd,timeout=15).splitlines()
        hello, listed, review = [json.loads(x)['result'] for x in lines]
        assert hello['protocolVersion']=='2025-06-18'
        tools = listed['tools']
        assert len(tools)==8 and all(t['annotations']['readOnlyHint'] for t in tools)
        assert read('lhm.plugin.json')['tools']==tools
        result = json.loads(review['content'][0]['text'])
        assert result['due_now_atomic']=='0' and result['checkout_enabled'] is False
        assert result['payment_requirements'] is None and not result['paid']
print('5 launch configs, 8 tool definitions, zero-due checkout passed')
