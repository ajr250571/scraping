import json, glob, collections, sys
sys.path.insert(0, "scripts")
from fetch_catalog import call_tool

d = call_tool("get_product", {"catalog": {"id": "360292686"}})
open("raw/get_product_sample.json", "w", encoding="utf-8").write(json.dumps(d, ensure_ascii=False, indent=1))
print("get_product top keys:", list(d.keys()))
p = d.get("product") or (d.get("products") or [None])[0]
if isinstance(p, dict):
    print("product keys:", list(p.keys()))
    print("variants keys:", list((p.get("variants") or [{}])[0].keys()))
    print("options:", p.get("options"))
    print("messages:", d.get("messages"))

mcp = json.load(open("raw/catalog/all_products.json", encoding="utf-8"))
mp = next(x for x in mcp["products"] if x["id"] == "360292686")
print("keys only in get_product:", set(p.keys()) - set(mp.keys()) if isinstance(p, dict) else None)
print("keys only in search_catalog:", set(mp.keys()) - set(p.keys()) if isinstance(p, dict) else None)

# scan JSON-LD product keys
keys = collections.Counter()
offer_keys = collections.Counter()
for f in glob.glob("raw/pages/*.json"):
    pg = json.load(open(f, encoding="utf-8"))
    pj = pg.get("product_jsonld") or {}
    for k in pj:
        keys[k] += 1
    off = pj.get("offers")
    if isinstance(off, dict):
        for k in off:
            offer_keys[k] += 1
print("JSON-LD product keys:", dict(keys))
print("JSON-LD offers keys:", dict(offer_keys))
