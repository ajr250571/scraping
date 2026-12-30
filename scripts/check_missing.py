import json

cat = json.load(open("raw/catalog/all_products.json", encoding="utf-8"))
nomedia, nobrand = [], []
for p in cat["products"]:
    pid = str(p["id"])
    page = json.load(open(f"raw/pages/{pid}.json", encoding="utf-8"))
    parsed = page.get("parsed") or {}
    lsp = page.get("ls_product") or {}
    if not p.get("media"):
        lv = page.get("ls_variants") or []
        nomedia.append({
            "id": pid, "title": p["title"], "handle": p["handle"],
            "og_image": page["head"]["meta"].get("og:image"),
            "variant_image_url": [v.get("image_url") for v in lv],
            "variant_image": [v.get("image") for v in lv],
            "page_media_count": len(p.get("media") or []),
        })
    if not (parsed.get("brand") or lsp.get("brand")):
        nobrand.append((pid, p["title"], parsed.get("brand"), lsp.get("brand"), p.get("categories")))

print("NO MEDIA:", len(nomedia))
for x in nomedia:
    print(json.dumps(x, ensure_ascii=False))
print("NO BRAND:", len(nobrand))
for x in nobrand:
    print(x)
