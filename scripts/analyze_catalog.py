import json, collections, re

d = json.load(open("raw/catalog/all_products.json", encoding="utf-8"))
prods = d["products"]
print("products:", len(prods))
nv = collections.Counter(len(p.get("variants", [])) for p in prods)
print("variants per product distribution:", dict(sorted(nv.items())))
tot_variants = sum(len(p.get("variants", [])) for p in prods)
print("total variants:", tot_variants)
print("with options:", sum(1 for p in prods if p.get("options")))
print("with media:", sum(1 for p in prods if p.get("media")))

# keys of product
keys = collections.Counter()
for p in prods:
    for k in p:
        keys[k] += 1
print("product keys:", dict(keys))

# variant keys
vkeys = collections.Counter()
for p in prods:
    for v in p.get("variants", []):
        for k in v:
            vkeys[k] += 1
print("variant keys:", dict(vkeys))

# categories
cats = collections.Counter()
for p in prods:
    for c in p.get("categories", []):
        cats[(c.get("value"), c.get("taxonomy"))] += 1
print("categories:", len(cats))
for k, v in cats.most_common():
    print("  ", k, v)

# tags stats
tagc = collections.Counter()
for p in prods:
    for t in p.get("tags", []):
        tagc[t] += 1
print("distinct tags:", len(tagc), "top:", tagc.most_common(15))

# availability
avail = collections.Counter()
for p in prods:
    vs = p.get("variants", [])
    avail[any((v.get("availability") or {}).get("available") for v in vs)] += 1
print("products with any available variant:", dict(avail))

# media types
mt = collections.Counter()
for p in prods:
    for m in p.get("media", []):
        mt[m.get("type")] += 1
print("media types:", dict(mt))

# options structure example
with_options = [p for p in prods if p.get("options")]
print("example options:", json.dumps(with_options[0]["options"], ensure_ascii=False)[:1000] if with_options else None)
print("example variants:", json.dumps(with_options[0]["variants"][:2], ensure_ascii=False)[:1500] if with_options else None)

# check description plain present
print("missing description.plain:", sum(1 for p in prods if not ((p.get("description") or {}).get("plain"))))
print("missing description.html:", sum(1 for p in prods if not ((p.get("description") or {}).get("html"))))

# sitemap cross-check
locs = json.load(open("raw/locs.json", encoding="utf-8"))
prod_locs = [u for u in locs if re.search(r"/productos/[^/]+/?$", u)]
print("sitemap product urls:", len(prod_locs))
urls = {p.get("url", "").rstrip("/") for p in prods}
sm = {u.rstrip("/") for u in prod_locs}
print("in sitemap not in MCP:", len(sm - urls), list(sm - urls)[:5])
print("in MCP not in sitemap:", len(urls - sm), list(urls - sm)[:5])
