"""Etapa 1: extraer el catalogo completo via MCP (UCP) de Tiendanube.
Guarda cada pagina cruda en raw/catalog/page_NNN.json y los productos combinados en raw/catalog/all_products.json.
"""
import urllib.request
import urllib.error
import json
import gzip
import os
import sys
import time

UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
MCP = "https://ucp.tiendanube.com/stores/8035510/mcp"
OUTDIR = "raw/catalog"
PAGE_SIZE = 50


def call_tool(name, arguments, retries=5):
    payload = {
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": name, "arguments": arguments},
    }
    data = json.dumps(payload).encode("utf-8")
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(MCP, data=data, headers={
                "User-Agent": UA,
                "Content-Type": "application/json",
                "Accept": "application/json, text/event-stream",
                "Accept-Language": "es-AR,es;q=0.9",
            }, method="POST")
            with urllib.request.urlopen(req, timeout=120) as r:
                raw = r.read()
                if r.headers.get("Content-Encoding") == "gzip":
                    raw = gzip.decompress(raw)
            j = json.loads(raw.decode("utf-8"))
            if "error" in j:
                raise RuntimeError(f"jsonrpc error: {j['error']}")
            result = j["result"]
            if result.get("isError"):
                raise RuntimeError(f"tool error: {result}")
            text = result["content"][0]["text"]
            return json.loads(text)
        except Exception as e:  # noqa
            last = e
            wait = min(2 ** attempt, 30)
            print(f"  retry {attempt}/{retries} in {wait}s: {e!r}", flush=True)
            time.sleep(wait)
    raise last


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    all_products = []
    cursor = None
    page = 0
    total_count = None
    while True:
        page += 1
        pagination = {"limit": PAGE_SIZE}
        if cursor:
            pagination["cursor"] = cursor
        print(f"page {page} cursor={cursor!r} ...", flush=True)
        data = call_tool("search_catalog", {"catalog": {"pagination": pagination}})
        prods = data.get("products", [])
        total_count = (data.get("pagination") or {}).get("total_count", total_count)
        with open(os.path.join(OUTDIR, f"page_{page:03d}.json"), "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f"  products={len(prods)} total_count={total_count} "
              f"messages={data.get('messages')}", flush=True)
        all_products.extend(prods)
        pg = data.get("pagination") or {}
        if not pg.get("has_next_page"):
            break
        cursor = pg.get("cursor")
        if not cursor:
            print("WARN: has_next_page pero sin cursor", flush=True)
            break
        if page > 100:
            print("WARN: corte por seguridad", flush=True)
            break
        time.sleep(0.4)

    # dedupe por id conservando orden
    seen = set()
    uniq = []
    for p in all_products:
        pid = str(p.get("id"))
        if pid in seen:
            continue
        seen.add(pid)
        uniq.append(p)
    with open(os.path.join(OUTDIR, "all_products.json"), "w", encoding="utf-8") as f:
        json.dump({"total_count": total_count, "count": len(uniq), "products": uniq},
                  f, ensure_ascii=False, indent=1)
    print(f"TOTAL fetched={len(all_products)} unique={len(uniq)} total_count={total_count}")
    if total_count and len(uniq) != total_count:
        print(f"ADVERTENCIA: faltan {total_count - len(uniq)} productos", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
