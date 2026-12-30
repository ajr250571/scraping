import json, re

locs = json.load(open("raw/locs.json", encoding="utf-8"))
prod, other = [], []
for u in locs:
    if re.search(r"/productos/[^/]+/?$", u):
        prod.append(u)
    else:
        other.append(u)
print("productos:", len(prod), "otras:", len(other))
for u in other:
    print(u)
