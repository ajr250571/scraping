import re

html = open("raw/product_sample.html", encoding="utf-8").read()
i = html.find('"stock":0,"sku":"1245"')
print("idx", i)
print(html[i - 2000:i + 300])
