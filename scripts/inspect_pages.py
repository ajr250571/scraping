import json, glob, collections

files = sorted(glob.glob("raw/pages/*.json"))
print("files:", len(files))
warn = collections.Counter()
for f in files:
    d = json.load(open(f, encoding="utf-8"))
    pid = d["id"]
    pj = d.get("product_jsonld") or {}
    lsp = d.get("ls_product") or {}
    lsv = d.get("ls_variants") or []
    parsed = d.get("parsed") or {}
    print(pid, "|", d.get("mcp_title"), "| brand:", parsed.get("brand"),
          "| weight:", parsed.get("weight"), "| sku:", parsed.get("sku"),
          "| variants:", len(lsv),
          "| stock:", [v.get("stock") for v in lsv],
          "| avail:", [v.get("available") for v in lsv],
          "| warns:", d.get("warnings"))
    for w in d.get("warnings", []):
        warn[w.split(":")[0]] += 1
    if pj:
        offers = pj.get("offers") or {}
        print("   ld offers:", {k: offers.get(k) for k in ("price", "priceCurrency", "availability", "priceValidUntil")},
              "| requires_shipping:", lsp.get("requires_shipping"))
    bc = d.get("breadcrumb_items") or []
    print("   breadcrumb:", [(x["name"], x["url"]) for x in bc])
print("warnings counter:", dict(warn))
