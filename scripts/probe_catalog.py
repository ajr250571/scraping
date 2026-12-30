import urllib.request, json, gzip, zlib

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"
MCP = "https://ucp.tiendanube.com/stores/8035510/mcp"

def call(payload):
    req = urllib.request.Request(MCP, data=json.dumps(payload).encode(), headers={
        "User-Agent": UA, "Content-Type": "application/json", "Accept": "application/json, text/event-stream"}, method="POST")
    with urllib.request.urlopen(req, timeout=120) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip": raw = gzip.decompress(raw)
        return raw.decode("utf-8", "replace")

def main():
    body = call({"jsonrpc": "2.0", "id": 3, "method": "tools/call", "params": {
        "name": "search_catalog", "arguments": {"catalog": {"pagination": {"limit": 3}}}}})
    open("raw/catalog_sample.json", "w", encoding="utf-8").write(body)
    j = json.loads(body)
    print(json.dumps(j, ensure_ascii=False, indent=1)[:6000])

if __name__ == "__main__":
    main()
