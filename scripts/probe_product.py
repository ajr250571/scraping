import urllib.request, gzip, zlib, re, json, os, sys

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-AR,es;q=0.9", "Accept-Encoding": "gzip, deflate"})
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip": raw = gzip.decompress(raw)
        elif r.headers.get("Content-Encoding") == "deflate": raw = zlib.decompress(raw)
        return raw.decode("utf-8", "replace")

def main():
    url = "https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80x190/"
    html = fetch(url)
    open("raw/product_sample.html", "w", encoding="utf-8").write(html)
    print("len", len(html))
    # JSON-LD blocks
    for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
        print("--- LD+JSON ---")
        print(m.group(1)[:3000])
    # meta
    for m in re.finditer(r'<meta[^>]+(?:property|name)="([^"]+)"[^>]*content="([^"]*)"', html):
        k, v = m.group(1), m.group(2)
        if any(x in k.lower() for x in ("og:", "product", "price", "currency", "brand", "description")):
            print("META", k, "=", v[:150])
    # look for product JSON variables
    for pat in (r'var\s+product\s*=\s*(\{.*?\});', r'LS\.product\s*=\s*(\{.*?\});', r'productData\s*=\s*(\{.*?\});', r'"product":\{'):
        for m in re.finditer(pat, html, re.S):
            print("VAR match", pat[:20], "->", m.group(0)[:300])
            break
    # script src / inline hints
    for m in re.finditer(r'<script[^>]*>(.*?)</script>', html, re.S):
        s = m.group(1)
        if "product" in s.lower() and ("price" in s.lower() or "variant" in s.lower()) and len(s) < 200000:
            print("INLINE SCRIPT len", len(s), s[:300].replace("\n", " "))
            break

if __name__ == "__main__":
    main()
