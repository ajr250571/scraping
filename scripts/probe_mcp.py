import urllib.request, json, gzip, zlib, os, sys

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
MCP = "https://ucp.tiendanube.com/stores/8035510/mcp"

def post(url, payload, extra=None):
    hdrs = {
        "User-Agent": UA,
        "Content-Type": "application/json",
        "Accept": "application/json, text/event-stream",
    }
    if extra: hdrs.update(extra)
    data = json.dumps(payload).encode()
    req = urllib.request.Request(url, data=data, headers=hdrs, method="POST")
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read()
        enc = r.headers.get("Content-Encoding", "")
        if enc == "gzip": raw = gzip.decompress(raw)
        elif enc == "deflate": raw = zlib.decompress(raw)
        ct = r.headers.get("Content-Type", "")
        body = raw.decode("utf-8", "replace")
        print("status", r.status, "ct", ct, "len", len(body))
        return body

def main():
    body = post(MCP, {"jsonrpc": "2.0", "id": 1, "method": "initialize", "params": {
        "protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "scraper", "version": "1.0"}}})
    print(body[:800])
    sid = None
    try:
        j = json.loads(body) if body.lstrip().startswith("{") else None
        if j and "result" in j:
            print("SERVER:", json.dumps(j["result"], ensure_ascii=False)[:600])
    except Exception as e:
        print("parse err", e)

    # tools/list
    b2 = post(MCP, {"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
    open("raw/tools_list.json", "w", encoding="utf-8").write(b2)
    try:
        j = json.loads(b2)
        tools = j.get("result", {}).get("tools", [])
        for t in tools:
            print("TOOL:", t.get("name"), "-", (t.get("description") or "")[:200])
    except Exception as e:
        print("tools parse err", e, b2[:500])

if __name__ == "__main__":
    main()
