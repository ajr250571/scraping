import json
p = json.load(open("raw/pages/360292686.json", encoding="utf-8"))
pj = p["product_jsonld"]
print(json.dumps(pj["offers"], ensure_ascii=False, indent=1))
print("weight:", pj.get("weight"))
