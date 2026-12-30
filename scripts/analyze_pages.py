import json, glob, collections, os

cat = json.load(open("raw/catalog/all_products.json", encoding="utf-8"))
prods = {str(p["id"]): p for p in cat["products"]}
files = sorted(glob.glob("raw/pages/*.json"))
print("page files:", len(files), "catalog:", len(prods))

warns = collections.Counter()
missing = collections.Counter()
price_mismatch = []
avail_mismatch = []
variant_count_mismatch = []
sku_mismatch = []
bc_names = collections.Counter()
langs = collections.Counter()
stock_avail = collections.Counter()
nvariants = collections.Counter()
title_mismatch = []

for f in files:
    d = json.load(open(f, encoding="utf-8"))
    pid = str(d.get("id"))
    p = prods.get(pid)
    if not p:
        print("no mcp for", pid)
        continue
    for w in d.get("warnings", []):
        warns[w] += 1
    parsed = d.get("parsed") or {}
    lsp = d.get("ls_product") or {}
    lsv = d.get("ls_variants") or []
    pj = d.get("product_jsonld") or {}
    head = d.get("head") or {}
    langs[head.get("lang")] += 1
    if not (parsed.get("brand") or lsp.get("brand")):
        missing["brand"] += 1
    if not parsed.get("weight"):
        missing["weight"] += 1
    if not parsed.get("sku"):
        missing["sku"] += 1
    if not lsv:
        missing["ls_variants"] += 1
    if not pj:
        missing["product_jsonld"] += 1
    if not d.get("breadcrumb_items"):
        missing["breadcrumb"] += 1
    for b in d.get("breadcrumb_items", []):
        if b.get("url") and "/productos/" not in b["url"] and b["url"].rstrip("/") != "https://hipercolchonerias.com.ar":
            bc_names[b["name"]] += 1

    nvariants[len(lsv)] += 1
    mvars = p.get("variants") or []
    if len(mvars) != len(lsv):
        variant_count_mismatch.append((pid, len(mvars), len(lsv)))

    # compare by variant id
    mbyid = {str(v["id"]): v for v in mvars}
    for lv in lsv:
        vid = str(lv.get("id"))
        mv = mbyid.get(vid)
        if not mv:
            continue
        mprice = (mv.get("price") or {}).get("amount")
        lprice = lv.get("price_number_raw")
        if mprice != lprice:
            price_mismatch.append((pid, vid, mprice, lprice))
        mavail = (mv.get("availability") or {}).get("available")
        lavail = lv.get("available")
        if bool(mavail) != bool(lavail):
            avail_mismatch.append((pid, vid, mavail, lavail))
        if (mv.get("sku") or "") != (lv.get("sku") or ""):
            sku_mismatch.append((pid, str(mv.get("sku")), str(lv.get("sku"))))
        stock_avail[(lavail, (lv.get("stock") or 0) > 0)] += 1

    if d.get("mcp_title") and pj and pj.get("name") and d["mcp_title"].strip() != pj["name"].strip():
        title_mismatch.append((pid, d["mcp_title"], pj["name"]))

print("warnings:", dict(warns))
print("missing:", dict(missing))
print("langs:", dict(langs))
print("n sizes of ls_variants:", dict(nvariants))
print("price mismatches:", len(price_mismatch), price_mismatch[:5])
print("availability mismatches:", len(avail_mismatch), avail_mismatch[:5])
print("variant count mismatches:", len(variant_count_mismatch), variant_count_mismatch[:5])
print("sku mismatches:", len(sku_mismatch), sku_mismatch[:5])
print("stock/avail combos:", dict(stock_avail))
print("title mismatch:", len(title_mismatch), title_mismatch[:3])
print("breadcrumb names distinct:", len(bc_names))
for k, v in bc_names.most_common():
    print("  BC", k, v)

# how many pages lack weight/brand etc details
print("catalog categories vs breadcrumb names diff:")
mcp_cats = set()
for p in cat["products"]:
    for c in p.get("categories", []):
        mcp_cats.add(c["value"])
print("mcp cats not in breadcrumbs:", sorted(mcp_cats - set(bc_names)))
print("breadcrumb cats not in mcp:", sorted(set(bc_names) - mcp_cats))

# total variant stock
tot_stock = 0
instock_products = 0
for f in files:
    d = json.load(open(f, encoding="utf-8"))
    lsv = d.get("ls_variants") or []
    s = sum((v.get("stock") or 0) for v in lsv)
    tot_stock += s
    if any(v.get("available") for v in lsv):
        instock_products += 1
print("total stock units:", tot_stock, "products with availability:", instock_products)
