import json, sys
sys.path.insert(0, "scripts")
from extract_utils import parse_product_page

html = open("raw/product_sample.html", encoding="utf-8").read()
title = "Colchón 1 Plaza JYV Ares Espuma 80x190"
r = parse_product_page(html, "https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80x190/", title)
print("warnings:", r["warnings"])
print("head title:", r["head"]["title"])
print("head meta keys:", list(r["head"]["meta"].keys()))
print("parsed:", json.dumps(r["parsed"], ensure_ascii=False)[:800])
print("breadcrumb:", json.dumps(r["breadcrumb_items"], ensure_ascii=False))
print("product jsonld name:", (r["product_jsonld"] or {}).get("name"))
print("ls_product:", json.dumps(r["ls_product"], ensure_ascii=False))
print("n ls_variants:", len(r["ls_variants"] or []))
if r["ls_variants"]:
    v = r["ls_variants"][0]
    print("variant keys:", list(v.keys()))
    print("installments providers:", list((v.get("installments_data_parsed") or {}).keys()))
print("n related:", len(r["related_products"]), [x["name"] for x in r["related_products"][:3]])
print("jsonld counts:", r["jsonld_counts"])
