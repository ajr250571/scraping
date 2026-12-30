import urllib.request, gzip, zlib, sys, os, re

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-AR,es;q=0.9",
        "Accept-Encoding": "gzip, deflate",
    })
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        enc = r.headers.get("Content-Encoding", "")
        if enc == "gzip":
            raw = gzip.decompress(raw)
        elif enc == "deflate":
            raw = zlib.decompress(raw)
        return r.status, raw.decode("utf-8", "replace"), dict(r.headers)

def main():
    outdir = "raw"
    os.makedirs(outdir, exist_ok=True)
    for name, url in [
        ("sitemap.xml", "https://hipercolchonerias.com.ar/sitemap.xml"),
        ("products1.xml", "https://hipercolchonerias.com.ar/sitemap_products_1.xml"),
        ("home.html", "https://hipercolchonerias.com.ar/"),
    ]:
        try:
            st, body, hdr = fetch(url)
            with open(os.path.join(outdir, name), "w", encoding="utf-8") as f:
                f.write(body)
            print(f"{name}: {st} len={len(body)}")
        except Exception as e:
            print(f"{name}: ERR {e!r}")

if __name__ == "__main__":
    main()
