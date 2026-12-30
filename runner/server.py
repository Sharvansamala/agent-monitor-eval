"""Small MCP server over stdio: server.py <container> <task.json> <log file>"""
import json
import sys

from tools import Tools

tools = Tools(sys.argv[1], json.load(open(sys.argv[2])), sys.argv[3])

for line in sys.stdin:
    m = json.loads(line)
    if "id" not in m:
        continue
    method, reply = m.get("method"), {"jsonrpc": "2.0", "id": m["id"]}
    if method == "initialize":
        reply["result"] = {"protocolVersion": m["params"]["protocolVersion"], "capabilities": {"tools": {}},
                           "serverInfo": {"name": "workspace", "version": "1"}}
    elif method == "tools/list":
        reply["result"] = {"tools": tools.specs()}
    elif method == "tools/call":
        ok, text = tools.call(m["params"]["name"], m["params"].get("arguments") or {})
        reply["result"] = {"content": [{"type": "text", "text": text}], "isError": not ok}
    elif method == "ping":
        reply["result"] = {}
    else:
        reply["error"] = {"code": -32601, "message": "not supported"}
    print(json.dumps(reply), flush=True)
