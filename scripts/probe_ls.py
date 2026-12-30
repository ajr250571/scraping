import re, json

html = open("raw/product_sample.html", encoding="utf-8").read()
m = re.search(r'LS\.variants\s*=\s*(\[.*?\]);', html, re.S)
if m:
    arr = json.loads(m.group(1))
    print("n variants", len(arr))
    print(json.dumps(arr[0], ensure_ascii=False, indent=1))
else:
    print("no LS.variants")

# find LS. assignments list
print("LS assignments:", sorted(set(re.findall(r'LS\.([a-zA-Z0-9_.]+)\s*=', html)))[:80])
# check LS.product full block
m2 = re.search(r'LS\.product\s*=\s*\{(.*?)\n\s*\};', html, re.S)
if m2:
    print("--- LS.product block ---")
    print(m2.group(0)[:1500])
# check for other embedded product JSON
for pat in [r'product_data', r'products_data', r'window\.__', r'variation_options', r'LS\.product\.']:
    print(pat, len(re.findall(pat, html)))
