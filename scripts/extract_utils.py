"""Utilidades de extraccion de datos de paginas de producto de Tiendanube."""
import re
import json
from html.parser import HTMLParser
from urllib.parse import urljoin


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")


# --------------------------------------------------------------------------- #
# Meta / title / canonical
# --------------------------------------------------------------------------- #
class _MetaParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.meta = []
        self.title_parts = []
        self._in_title = False
        self.lang = None
        self.canonical = None

    def handle_starttag(self, tag, attrs):
        d = {k.lower(): (v or "") for k, v in attrs}
        if tag == "html":
            self.lang = d.get("lang")
        elif tag == "meta":
            self.meta.append(d)
        elif tag == "title":
            self._in_title = True
        elif tag == "link":
            rels = (d.get("rel") or "").lower().split()
            if "canonical" in rels:
                self.canonical = d.get("href")

    def handle_endtag(self, tag):
        if tag == "title":
            self._in_title = False

    def handle_data(self, data):
        if self._in_title:
            self.title_parts.append(data)


def parse_head(html):
    p = _MetaParser()
    try:
        p.feed(html)
    except Exception:
        pass
    meta_by_key = {}
    for d in p.meta:
        key = d.get("name") or d.get("property") or d.get("itemprop") or d.get("http-equiv")
        if not key:
            continue
        meta_by_key.setdefault(key.lower(), d.get("content", ""))
    title = "".join(p.title_parts).strip()
    return {
        "title": title,
        "lang": p.lang,
        "canonical": p.canonical,
        "meta": meta_by_key,
    }


# --------------------------------------------------------------------------- #
# JSON-LD
# --------------------------------------------------------------------------- #
_LD_RE = re.compile(
    r'<script[^>]*type=["\']application/ld\+json["\'][^>]*>(.*?)</script>',
    re.S | re.I)


def parse_ld_json(html):
    blocks = []
    errors = []
    for m in _LD_RE.finditer(html):
        txt = m.group(1).strip().strip("\ufeff")
        if not txt:
            continue
        try:
            blocks.append(json.loads(txt))
        except Exception as e:  # noqa
            # intentar arreglar BOM / espacios
            try:
                blocks.append(json.loads(txt.encode("utf-8").decode("utf-8-sig")))
            except Exception:
                errors.append(f"ld+json parse: {e}")
    return blocks, errors


def _iter_objects(obj):
    """Itera todos los dicts anidados (para encontrar WebPage/Product/Breadcrumb)."""
    if isinstance(obj, dict):
        yield obj
        for v in obj.values():
            yield from _iter_objects(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _iter_objects(v)


def _norm_url(u):
    if not u or not isinstance(u, str):
        return ""
    return u.split("#")[0].split("?")[0].rstrip("/").lower()


def _name_of(x):
    if isinstance(x, dict):
        return x.get("name") or ""
    if isinstance(x, str):
        return x
    return ""


def _first(x):
    if isinstance(x, list):
        return x[0] if x else None
    return x


def find_jsonld(blocks, page_url, title_hint):
    """Devuelve (webpage, product, breadcrumb, related_products, warnings)."""
    warnings = []
    products = []
    webpages = []
    breadcrumbs = []
    orgs = []
    for b in blocks:
        for o in _iter_objects(b):
            typ = o.get("@type")
            types = [typ] if isinstance(typ, str) else (typ if isinstance(typ, list) else [])
            types_l = {str(t).lower() for t in types if t}
            if "product" in types_l:
                products.append(o)
            if "webpage" in types_l or "itempage" in types_l:
                webpages.append(o)
            if "breadcrumblist" in types_l:
                breadcrumbs.append(o)
            if "organization" in types_l:
                orgs.append(o)

    page_norm = _norm_url(page_url)
    # --- producto principal ---
    main = None
    for p in products:
        cands = []
        if isinstance(p.get("@id"), str):
            cands.append(p["@id"])
        off = p.get("offers")
        if isinstance(off, dict):
            cands.append(off.get("url"))
        elif isinstance(off, list) and off and isinstance(off[0], dict):
            cands.append(off[0].get("url"))
        mep = p.get("mainEntityOfPage")
        if isinstance(mep, dict):
            cands.append(mep.get("@id") or mep.get("url"))
        elif isinstance(mep, str):
            cands.append(mep)
        if any(_norm_url(c) == page_norm for c in cands if c):
            main = p
            break
    if main is None:
        for p in products:
            if title_hint and _name_of(p).strip() == title_hint.strip():
                main = p
                break
    if main is None and products:
        main = products[0]
        warnings.append("product_jsonld: seleccionado por defecto (sin match de URL/titulo)")

    # producto principal puede estar dentro de mainEntity de la WebPage
    webpage = next((w for w in webpages if "breadcrumb" in w), webpages[0] if webpages else None)
    if main is None and webpage and isinstance(webpage.get("mainEntity"), dict):
        me = webpage["mainEntity"]
        if str(me.get("@type", "")).lower() == "product":
            main = me

    breadcrumb = (webpage or {}).get("breadcrumb")
    if isinstance(breadcrumb, list):
        breadcrumb = breadcrumb[0] if breadcrumb else None
    if not isinstance(breadcrumb, dict):
        # buscar un BreadcrumbList cuyo ultimo item no sea el producto
        breadcrumb = None
        for bc in breadcrumbs:
            items = bc.get("itemListElement") or []
            if items and any(_norm_url(_get_item_url(it)) == page_norm for it in items):
                continue
            breadcrumb = bc
            break

    related = [p for p in products if p is not main]

    def bc_items(bc):
        items = []
        if not isinstance(bc, dict):
            return items
        for it in bc.get("itemListElement") or []:
            if not isinstance(it, dict):
                continue
            items.append({
                "position": it.get("position"),
                "name": _name_of(it.get("name")) or _name_of(it.get("item")),
                "url": _get_item_url(it),
            })
        items.sort(key=lambda x: (x["position"] if isinstance(x["position"], int) else 10 ** 6))
        return items

    breadcrumb_items = bc_items(breadcrumb)
    return {
        "webpage": webpage,
        "product": main,
        "breadcrumb": breadcrumb,
        "breadcrumb_items": breadcrumb_items,
        "related_products": related,
        "organization": orgs[0] if orgs else None,
        "warnings": warnings,
        "counts": {
            "ld_blocks": len(blocks),
            "products": len(products),
            "webpages": len(webpages),
            "breadcrumbs": len(breadcrumbs),
        },
    }


def _get_item_url(it):
    item = it.get("item") if isinstance(it, dict) else it
    if isinstance(item, dict):
        return item.get("@id") or item.get("url")
    if isinstance(item, str):
        return item
    return None


# --------------------------------------------------------------------------- #
# LS.variants (JSON embebido en la pagina)
# --------------------------------------------------------------------------- #
def extract_js_json_assignment(html, varname):
    """Extrae la expresion JSON asignada a `varname` usando balance de brackets."""
    m = re.search(re.escape(varname) + r"\s*=\s*", html)
    if not m:
        return None, "assignment not found"
    i = m.end()
    # saltar espacios
    while i < len(html) and html[i] in " \t\r\n":
        i += 1
    if i >= len(html):
        return None, "empty assignment"
    opener = html[i]
    if opener not in "[{":
        return None, f"unexpected opener {opener!r}"
    closer = "]" if opener == "[" else "}"
    depth = 0
    in_str = False
    quote = None
    esc = False
    start = i
    end = None
    while i < len(html):
        c = html[i]
        if in_str:
            if esc:
                esc = False
            elif c == "\\":
                esc = True
            elif c == quote:
                in_str = False
        else:
            if c in "\"'":
                in_str = True
                quote = c
            elif c == opener:
                depth += 1
            elif c == closer:
                depth -= 1
                if depth == 0:
                    end = i + 1
                    break
        i += 1
    if end is None:
        return None, "unbalanced"
    txt = html[start:end]
    try:
        return json.loads(txt), None
    except Exception as e:  # noqa
        return None, f"json parse: {e}"


def js_unescape(s):
    if not isinstance(s, str):
        return s
    s = re.sub(r"\\u([0-9a-fA-F]{4})", lambda mm: chr(int(mm.group(1), 16)), s)
    repl = {"\\n": "\n", "\\r": "\r", "\\t": "\t", "\\'": "'", '\\"': '"', "\\\\": "\\", "\\/": "/"}
    out = []
    i = 0
    while i < len(s):
        if s[i] == "\\" and i + 1 < len(s):
            two = s[i:i + 2]
            if two in repl:
                out.append(repl[two])
                i += 2
                continue
        out.append(s[i])
        i += 1
    return "".join(out)


def extract_ls_product(html):
    """Extrae campos basicos del bloque JS `LS.product = { ... }`."""
    res = {}
    m = re.search(r"LS\.product\s*=\s*\{(.*?)\n\s*\};", html, re.S)
    if not m:
        return None
    block = m.group(1)

    def sfield(name):
        mm = re.search(name + r"\s*:\s*'((?:\\'|[^'])*)'", block)
        return js_unescape(mm.group(1)) if mm else None

    mid = re.search(r"\bid\s*:\s*(\d+)", block)
    rs = re.search(r"requires_shipping\s*:\s*(true|false)", block)
    tags_m = re.search(r"tags\s*:\s*\[(.*?)\]", block, re.S)
    tags = []
    if tags_m:
        tags = [js_unescape(t) for t in re.findall(r"'((?:\\'|[^'])*)'", tags_m.group(1))]
    res = {
        "id": mid.group(1) if mid else None,
        "name": sfield("name"),
        "brand": sfield("brand"),
        "requires_shipping": (rs.group(1) == "true") if rs else None,
        "tags": tags,
    }
    return res


# --------------------------------------------------------------------------- #
# Parseo de la pagina completa
# --------------------------------------------------------------------------- #
def parse_product_page(html, url, title_hint=None):
    warnings = []
    head = parse_head(html)
    blocks, ld_errors = parse_ld_json(html)
    warnings.extend(ld_errors)
    ld = find_jsonld(blocks, url, title_hint or head.get("title", ""))
    warnings.extend(ld["warnings"])

    variants, err = extract_js_json_assignment(html, "LS.variants")
    if err:
        warnings.append(f"LS.variants: {err}")
        variants = None

    ls_product = extract_ls_product(html)
    if ls_product is None:
        warnings.append("LS.product: no encontrado")

    # parsear installments_data (string JSON dentro de la variante)
    if isinstance(variants, list):
        for v in variants:
            if not isinstance(v, dict):
                continue
            inst = v.get("installments_data")
            if isinstance(inst, str) and inst.strip():
                try:
                    v["installments_data_parsed"] = json.loads(inst)
                except Exception:
                    pass

    product = ld["product"]
    # normalizar weight
    weight = _first(product.get("weight")) if isinstance(product, dict) else None
    if isinstance(weight, dict):
        try:
            weight = {"value": float(weight.get("value")), "unit": weight.get("unitCode")}
        except Exception:
            pass
    elif weight is not None:
        weight = None

    brand = None
    if isinstance(product, dict):
        b = _first(product.get("brand"))
        if isinstance(b, dict):
            brand = b.get("name") or b.get("@id")
        elif isinstance(b, str):
            brand = b

    gtin = None
    mpn = None
    if isinstance(product, dict):
        for k in ("gtin14", "gtin13", "gtin12", "gtin8", "gtin"):
            if product.get(k):
                gtin = product.get(k)
                break
        mpn = product.get("mpn")

    return {
        "url": url,
        "fetched_at": None,
        "html_bytes": len(html.encode("utf-8", "replace")),
        "head": head,
        "breadcrumb_items": ld["breadcrumb_items"],
        "product_jsonld": product,
        "webpage_jsonld": ld["webpage"],
        "organization": ld["organization"],
        "related_products": [{
            "name": _name_of(r),
            "url": _norm_url_url(r),
            "sku": r.get("sku"),
            "price": ((r.get("offers") or {}).get("price") if isinstance(r.get("offers"), dict) else None),
        } for r in ld["related_products"]],
        "ls_product": ls_product,
        "ls_variants": variants,
        "parsed": {
            "brand": brand,
            "weight": weight,
            "sku": product.get("sku") if isinstance(product, dict) else None,
            "gtin": gtin,
            "mpn": mpn,
            "name": _name_of(product) if isinstance(product, dict) else None,
            "description": product.get("description") if isinstance(product, dict) else None,
        },
        "jsonld_counts": ld["counts"],
        "warnings": warnings,
    }


def _norm_url_url(p):
    if not isinstance(p, dict):
        return None
    mep = p.get("mainEntityOfPage")
    if isinstance(mep, dict):
        return mep.get("@id")
    if isinstance(mep, str):
        return mep
    return p.get("@id")
