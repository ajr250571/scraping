import json, glob, collections

files = sorted(glob.glob("raw/categories/*.json"))
print("category files:", len(files))
cat = json.load(open("raw/catalog/all_products.json", encoding="utf-8"))
mcp_cats = collections.Counter()
for p in cat["products"]:
    for c in p.get("categories", []):
        mcp_cats[c["value"]] += 1
bc_names = collections.Counter()
for f in files:
    d = json.load(open(f, encoding="utf-8"))
    items = d.get("breadcrumb_items") or []
    trail = " > ".join(x["name"] for x in items)
    print(f"{d['slug']:55s} | H1={d.get('h1')!r:35s} | BC={trail} | listed={d.get('product_count_listed')}")
    for x in items:
        if x["name"] != "Inicio":
            bc_names[x["name"]] += 1

print("\n--- category names in pages but not in MCP categories ---")
print(sorted(set(bc_names) - set(mcp_cats)))
print("\n--- MCP categories without a category page match ---")
print(sorted(set(mcp_cats) - set(bc_names)))

# Duplicate-name pages (same name, different URLs)
print("\n--- names with multiple URLs ---")
by_name = collections.defaultdict(list)
for f in files:
    d = json.load(open(f, encoding="utf-8"))
    items = [x for x in (d.get("breadcrumb_items") or []) if x["name"] != "Inicio"]
    leaf = items[-1] if items else None
    if leaf:
        by_name[leaf["name"]].append((leaf["url"], d["url"]))
for k, v in by_name.items():
    if len(v) > 1:
        print(k, v)
