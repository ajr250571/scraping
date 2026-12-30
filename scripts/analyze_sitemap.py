import re, collections, urllib.request, gzip, zlib, os, json

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept-Encoding": "gzip, deflate", "Accept-Language": "es-AR,es;q=0.9"})
    with urllib.request.urlopen(req, timeout=60) as r:
        raw = r.read()
        enc = r.headers.get("Content-Encoding", "")
        if enc == "gzip": raw = gzip.decompress(raw)
        elif enc == "deflate": raw = zlib.decompress(raw)
        return raw.decode("utf-8", "replace")

def main():
    sm = open("raw/sitemap.xml", encoding="utf-8").read()
    locs = re.findall(r"<loc>([^<]+)</loc>", sm)
    print("total locs", len(locs))
    pats = collections.Counter()
    for u in locs:
        path = re.sub(r"https?://[^/]+", "", u).strip("/")
        segs = path.split("/") if path else [""]
        pats[(segs[0], len(segs))] += 1
    for k, v in pats.most_common(40):
        print(k, v)
    # save
    json.dump(locs, open("raw/locs.json", "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    try:
        print("--- agents.md ---")
        print(fetch("https://hipercolchonerias.com.ar/agents.md")[:3000])
    except Exception as e:
        print("agents.md ERR", e)

if __name__ == "__main__":
    main()
