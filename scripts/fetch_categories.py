"""Etapa 3: descargar paginas de categoria/coleccion del sitemap y extraer metadatos.
Guarda raw/categories/<slug>.json
"""
import json
import os
import re
import sys
import time
import random
import html as htmlmod
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fetch_pages import fetch_html  # noqa: E402
from extract_utils import parse_head, parse_ld_json, find_jsonld  # noqa: E402

OUTDIR = "raw/categories"
CATALOG = "raw/catalog/all_products.json"
LOCS = "raw/locs.json"

STATIC_PATHS = {
    "", "contacto", "productos", "sucursales", "nosotros", "prestamos",
    "medios-de-pago", "medios-de-envio", "politicas-de-devolucion", "test",
    "coupons", "sitemap_blog.xml", "agents.md",
}


def is_static(url):
    path = url.split("://", 1)[-1]
    path = path.split("/", 1)[1] if "/" in path else ""
    path = path.strip("/")
    if path in STATIC_PATHS:
        return True
    # productos/<slug> son productos
    if re.match(r"^productos/[^/]+/?$", path):
        return True
    return False


def clean_h1(html):
    m = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S | re.I)
    if not m:
        return None
    txt = re.sub(r"<[^>]+>", " ", m.group(1))
    txt = htmlmod.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def main():
    os.makedirs(OUTDIR, exist_ok=True)
    locs = json.load(open(LOCS, encoding="utf-8"))
    urls = [u for u in locs if not is_static(u)]
    print("candidate category pages:", len(urls), flush=True)
    ok = skip = err = 0
    for i, url in enumerate(urls, 1):
        slug = url.split("://", 1)[-1].split("/", 1)[1].strip("/")
        fname = re.sub(r"[^a-zA-Z0-9._-]+", "_", slug) or "home"
        out = os.path.join(OUTDIR, fname + ".json")
        if os.path.exists(out) and os.path.getsize(out) > 100:
            skip += 1
            continue
        try:
            time.sleep(random.uniform(0.12, 0.3))
            status, html = fetch_html(url)
            head = parse_head(html)
            blocks, ld_errors = parse_ld_json(html)
            ld = find_jsonld(blocks, url, None)
            rec = {
                "url": url,
                "slug": slug,
                "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "http_status": status,
                "html_bytes": len(html.encode("utf-8", "replace")),
                "head": head,
                "h1": clean_h1(html),
                "webpage": ld.get("webpage"),
                "breadcrumb_items": ld.get("breadcrumb_items"),
                "organization": ld.get("organization"),
                "product_count_listed": len(ld.get("related_products") or []) +
                                          (1 if ld.get("product") else 0),
                "first_products": [
                    {
                        "name": (p.get("name") if isinstance(p, dict) else None),
                        "sku": (p.get("sku") if isinstance(p, dict) else None),
                        "url": (
                            (p.get("offers") or {}).get("url")
                            if isinstance(p, dict) and isinstance(p.get("offers"), dict) else None
                        ),
                    }
                    for p in ([ld.get("product")] if ld.get("product") else []) +
                             (ld.get("related_products") or [])[:12]
                ],
                "warnings": ld.get("warnings", []) + ld_errors,
            }
            with open(out + ".tmp", "w", encoding="utf-8") as f:
                json.dump(rec, f, ensure_ascii=False)
            os.replace(out + ".tmp", out)
            ok += 1
            print(f"  {i}/{len(urls)} ok {url} -> H1={rec['h1']!r}", flush=True)
        except Exception as e:  # noqa
            err += 1
            print(f"  {i}/{len(urls)} ERROR {url}: {e!r}", flush=True)

    print(f"categorias: ok={ok} skip={skip} err={err}")


if __name__ == "__main__":
    main()
