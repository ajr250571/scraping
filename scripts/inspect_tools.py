import json

j = json.load(open("raw/tools_list.json", encoding="utf-8"))
for t in j["result"]["tools"]:
    if t["name"] in ("search_catalog", "get_product", "lookup_catalog"):
        print("=" * 20, t["name"])
        print("DESC:", t.get("description"))
        print(json.dumps(t.get("inputSchema"), ensure_ascii=False, indent=1)[:4000])
