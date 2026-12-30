import urllib.request, json, gzip, sys

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
MCP = "https://ucp.tiendanube.com/stores/8035510/mcp"

def call_tool(name, arguments):
    payload = {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {"name": name, "arguments": arguments}}
    req = urllib.request.Request(MCP, data=json.dumps(payload).encode(), headers={
        "User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip": raw = gzip.decompress(raw)
    j = json.loads(raw.decode("utf-8"))
    text = j["result"]["content"][0]["text"]
    return json.loads(text)

if __name__ == "__main__":
    data = call_tool("search_catalog", {"catalog": {"pagination": {"limit": 50}}})
    print("keys:", list(data.keys()))
    print("n products:", len(data.get("products", [])))
    print("pagination:", json.dumps(data.get("pagination"), ensure_ascii=False))
    print("messages:", json.dumps(data.get("messages"), ensure_ascii=False)[:500])
    # check accents in encoded file
    s = json.dumps(data, ensure_ascii=False)
    print("sample title:", data["products"][0]["title"])
    print("has replacement char:", "\ufffd" in s)
