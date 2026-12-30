import urllib.request, gzip, zlib, re, json

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-AR,es;q=0.9", "Accept-Encoding": "gzip, deflate"})
    with urllib.request.urlopen(req, timeout=90) as r:
        raw = r.read()
        if r.headers.get("Content-Encoding") == "gzip": raw = gzip.decompress(raw)
        elif r.headers.get("Content-Encoding") == "deflate": raw = zlib.decompress(raw)
        return r.status, raw.decode("utf-8", "replace")

def main():
    for url in ["https://hipercolchonerias.com.ar/colchones/", "https://hipercolchonerias.com.ar/yubrinazo/"]:
        st, html = fetch(url)
        print("====", url, st, len(html))
        for m in re.finditer(r'<script[^>]*type="application/ld\+json"[^>]*>(.*?)</script>', html, re.S):
            txt = m.group(1).strip()
            try:
                j = json.loads(txt)
                print("LD type:", j.get("@type"), "name:", str(j.get("name"))[:80])
                if j.get("@type") in ("CollectionPage", "BreadcrumbList") or "breadcrumb" in j:
                    print(json.dumps(j, ensure_ascii=False)[:1200])
            except Exception as e:
                print("LD parse fail", e)
        m = re.search(r'<h1[^>]*>(.*?)</h1>', html, re.S)
        print("H1:", re.sub(r"<[^>]+>", " ", m.group(1)).strip()[:120] if m else None)
        # product cards?
        print("product links:", len(re.findall(r'/productos/[a-z0-9\-]+/', html)))
        # pagination hint
        for pat in ("pagination", "page=", "total_count"):
            print(pat, html.count(pat))

if __name__ == "__main__":
    main()
