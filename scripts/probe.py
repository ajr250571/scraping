import urllib.request
import json
import sys

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Safari/537.36"

def get(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": UA,
        "Accept": "application/json,text/html;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "keep-alive",
    })
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            raw = r.read()
            enc = r.headers.get("Content-Encoding", "")
            print("status", r.status, "len", len(raw), "enc", enc, "ct", r.headers.get("Content-Type"))
            print({k: v for k, v in r.headers.items()})
            return raw
    except Exception as e:
        print("ERR", repr(e))
        return None

if __name__ == "__main__":
    for url in ["https://hipercolchonerias.com.ar/products.json?page=1&limit=2",
                "https://hipercolchonerias.com.ar/"]:
        print("====", url)
        raw = get(url)
        if raw:
            print(raw[:300])
