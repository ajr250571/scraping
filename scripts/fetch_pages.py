"""Etapa 2: descargar la pagina de cada producto y extraer datos adicionales.

Uso:
    python scripts/fetch_pages.py [--limit N] [--workers N] [--force]

Guarda un JSON por producto en raw/pages/<product_id>.json
Es reanudable: si el archivo ya existe y es valido, se saltea (salvo --force).
"""
import argparse
import json
import os
import random
import sys
import time
import gzip
import zlib
import urllib.request
import urllib.error
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from extract_utils import parse_product_page, UA  # noqa: E402

OUTDIR = "raw/pages"
ERRDIR = "raw/pages_errors"
CATALOG = "raw/catalog/all_products.json"


def fetch_html(url, timeout=90, retries=5):
    headers = {
        "User-Agent": UA,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "es-AR,es;q=0.9,en;q=0.8",
        "Accept-Encoding": "gzip, deflate",
        "Connection": "close",
    }
    last = None
    for attempt in range(1, retries + 1):
        try:
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                raw = r.read()
                enc = (r.headers.get("Content-Encoding") or "").lower()
                if enc == "gzip":
                    raw = gzip.decompress(raw)
                elif enc == "deflate":
                    try:
                        raw = zlib.decompress(raw)
                    except zlib.error:
                        raw = zlib.decompress(raw, -zlib.MAX_WBITS)
                return r.status, raw.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            last = e
            if e.code == 404:
                raise RuntimeError(f"HTTP 404 {url}") from e
            if e.code in (429, 500, 502, 503, 504):
                wait = min(2 ** attempt + random.uniform(0, 1), 45)
                time.sleep(wait)
                continue
            raise RuntimeError(f"HTTP {e.code} {url}") from e
        except Exception as e:  # noqa
            last = e
            wait = min(2 ** attempt + random.uniform(0, 1), 45)
            time.sleep(wait)
    raise RuntimeError(f"agotados reintentos: {last!r}")


def process_product(prod, force=False):
    pid = str(prod["id"])
    out_path = os.path.join(OUTDIR, f"{pid}.json")
    if not force and os.path.exists(out_path) and os.path.getsize(out_path) > 100:
        try:
            with open(out_path, encoding="utf-8") as f:
                existing = json.load(f)
            if existing.get("parsed") and existing.get("ls_variants") is not None:
                return pid, "skip", None
        except Exception:
            pass

    url = prod["url"]
    t0 = time.time()
    # pequeña espera aleatoria para repartir carga
    time.sleep(random.uniform(0.12, 0.35))
    status, html = fetch_html(url)
    extracted = parse_product_page(html, url, prod.get("title"))
    extracted["id"] = pid
    extracted["fetched_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    extracted["http_status"] = status
    extracted["elapsed_s"] = round(time.time() - t0, 2)
    # guardar el producto MCP basico para trazabilidad del join
    extracted["mcp_title"] = prod.get("title")
    extracted["mcp_handle"] = prod.get("handle")
    tmp = out_path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(extracted, f, ensure_ascii=False)
    os.replace(tmp, out_path)
    return pid, "ok", None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    os.makedirs(OUTDIR, exist_ok=True)
    os.makedirs(ERRDIR, exist_ok=True)
    catalog = json.load(open(CATALOG, encoding="utf-8"))
    prods = catalog["products"]
    if args.limit:
        prods = prods[:args.limit]

    # pendientes
    pending = []
    for p in prods:
        path = os.path.join(OUTDIR, f"{p['id']}.json")
        if args.force or not os.path.exists(path):
            pending.append(p)
    print(f"productos={len(prods)} pendientes={len(pending)} workers={args.workers}", flush=True)

    ok = skip = err = 0
    errors = []
    started = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = {ex.submit(process_product, p, args.force): p for p in pending}
        done = 0
        for fut in as_completed(futs):
            p = futs[fut]
            done += 1
            try:
                pid, st, _ = fut.result()
                if st == "ok":
                    ok += 1
                elif st == "skip":
                    skip += 1
            except Exception as e:  # noqa
                err += 1
                errors.append({"id": p["id"], "url": p["url"], "error": repr(e)})
                with open(os.path.join(ERRDIR, f"{p['id']}.json"), "w", encoding="utf-8") as f:
                    json.dump(errors[-1], f, ensure_ascii=False)
                print(f"ERROR {p['id']}: {e!r}", flush=True)
            if done % 25 == 0 or done == len(pending):
                elapsed = time.time() - started
                rate = done / elapsed if elapsed else 0
                print(f"  {done}/{len(pending)} ok={ok} skip={skip} err={err} "
                      f"rate={rate:.2f}/s eta={(len(pending)-done)/rate if rate else 0:.0f}s",
                      flush=True)

    summary = {
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "requested": len(prods), "ok": ok, "skip": skip, "errors": err,
        "elapsed_s": round(time.time() - started, 1),
        "error_list": errors,
    }
    with open("raw/pages_fetch_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "error_list"}, ensure_ascii=False))
    if err:
        sys.exit(3)


if __name__ == "__main__":
    main()
