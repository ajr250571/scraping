"""Etapa 4: construir la base SQLite a partir de los JSON extraidos.

Fuentes:
  raw/catalog/all_products.json   -> catalogo MCP (productos, variantes, media, tags, categorias)
  raw/pages/<id>.json             -> pagina HTML de cada producto (stock, marca, peso, SEO, breadcrumbs, cuotas)
  raw/categories/<slug>.json      -> paginas de categoria/coleccion (metadatos y jerarquia)

Salida: hipercolchonerias.db
"""
import json
import glob
import os
import re
import sqlite3
import sys
from datetime import datetime, timezone
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(ROOT, "hipercolchonerias.db")
CATALOG = os.path.join(ROOT, "raw", "catalog", "all_products.json")
PAGES_DIR = os.path.join(ROOT, "raw", "pages")
CATS_DIR = os.path.join(ROOT, "raw", "categories")

WS_RE = re.compile(r"\s+")

# ---- Ficha tecnica embebida en la descripcion del producto ----
# El sitio no expone atributos estructurados (variant_options = 0 filas): medida, altura,
# densidad, sensacion, peso soportado y color viajan como texto en un bloque "Ficha tecnica"
# dentro de description_plain. Estos regex extraen campos derivados de ese bloque.
FICHA_RE = re.compile(r"^[ \t]*Ficha\s+t[e\u00e9]cnica[ \t]*$", re.M)
SIZE_RE = re.compile(r"(\d{2,3}(?:[.,]\d+)?)\s*[x\u00d7]\s*(\d{2,3}(?:[.,]\d+)?)\s*cm", re.I)
SIZE_LABEL_RE = re.compile(r"\(([^)]+)\)")
CM_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*cm", re.I)
DENSITY_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*kg\s*/\s*m", re.I)
WEIGHT_RE = re.compile(r"(\d+(?:[.,]\d+)?)\s*kg", re.I)
PER_RE = re.compile(r"por\s+(persona|lado|plaza)", re.I)
COLOR_TITLE_RE = re.compile(
    r"\b(blanco|negro|gris|beige|azul|celeste|rosa|bordo|borgo\u00f1a|crudo|marfil|chocolate|natural)\b", re.I)


def _num(s):
    """'30,5' / '30.5' -> float."""
    try:
        return float(str(s).replace(",", "."))
    except (TypeError, ValueError):
        return None


def parse_specs_sheet(desc, title=None):
    """Devuelve (ficha, derivados) leyendo el bloque 'Ficha tecnica' de la descripcion.

    ficha: dict clave -> valor tal como lo publica el sitio (se guarda en products.specs_json).
    derivados: columnas tipadas derivadas de esa ficha. Nada se inventa: si la clave no
    aparece, el campo queda en NULL.
    """
    ficha = {}
    deriv = {
        "size_cm": None, "size_label": None, "thickness_cm": None, "firmness": None,
        "density_kg_m3": None, "material": None, "weight_supported_kg": None,
        "weight_supported_per": None, "color": None,
    }
    desc = desc or ""
    m = FICHA_RE.search(desc)
    if m:
        for line in desc[m.end():].split("\n")[1:]:
            s = line.strip()
            if s.startswith("\u00bf") or s.startswith("Preguntas"):
                break  # fin de la ficha: sigue "Para quien es?" / "Preguntas frecuentes"
            if not s or ":" not in s:
                continue
            key, val = s.split(":", 1)
            key, val = norm_name(key), norm_name(val)
            if key and val:
                ficha[key] = val

    if ficha:
        # Medida: "80 x 190 cm (1 plaza)"
        med = ficha.get("Medida")
        if med:
            sm = SIZE_RE.search(med)
            if sm:
                deriv["size_cm"] = f"{_fmt(sm.group(1))}x{_fmt(sm.group(2))}"
            lm = SIZE_LABEL_RE.search(med)
            if lm:
                deriv["size_label"] = norm_name(lm.group(1)).lower()
        # Altura / Altura del colchon: "28 cm" o "23 cm + 12 cm de patas" -> 23
        alt = ficha.get("Altura") or ficha.get("Altura del colch\u00f3n")
        if not alt:
            for k, v in ficha.items():
                if k.lower().startswith("altura"):
                    alt = v
                    break
        if alt:
            am = CM_RE.search(alt)
            if am:
                deriv["thickness_cm"] = _num(am.group(1))
        # Sensacion: "firme" / "blando" / "intermedia" / "extra firme"
        if ficha.get("Sensaci\u00f3n"):
            deriv["firmness"] = ficha["Sensaci\u00f3n"].lower()
        # Material + densidad: "espuma de alta densidad, 30 kg/m3"
        mat = ficha.get("Material") or ficha.get("Material del colch\u00f3n")
        if mat:
            deriv["material"] = mat
            dm = DENSITY_RE.search(mat)
            if dm:
                deriv["density_kg_m3"] = _num(dm.group(1))
        # Peso soportado: "hasta 110 kg por persona, aproximadamente"
        ps = ficha.get("Peso soportado")
        if ps:
            wm = WEIGHT_RE.search(ps)
            if wm:
                deriv["weight_supported_kg"] = _num(wm.group(1))
            pm = PER_RE.search(ps)
            if pm:
                deriv["weight_supported_per"] = pm.group(1).lower()
        # Color: solo 24 fichas lo traen; si falta, se busca en el titulo (bases sommier)
        if ficha.get("Color"):
            deriv["color"] = ficha["Color"].lower()

    if not deriv["color"] and title:
        tm = COLOR_TITLE_RE.search(title)
        if tm:
            deriv["color"] = tm.group(1).lower()

    return ficha, deriv


def _fmt(s):
    """'80,0' -> '80'; '190' -> '190' (para armar la medida canonica 80x190)."""
    v = _num(s)
    if v is None:
        return str(s).strip()
    return str(int(v)) if v == int(v) else str(v)


def norm_name(s):
    if s is None:
        return None
    return WS_RE.sub(" ", str(s)).strip()


def load_json(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def jdump(obj):
    if obj is None:
        return None
    return json.dumps(obj, ensure_ascii=False)


SCHEMA = """
CREATE TABLE meta (
    key TEXT PRIMARY KEY,
    value TEXT
);

CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    handle TEXT NOT NULL UNIQUE,
    url TEXT NOT NULL UNIQUE,
    title TEXT NOT NULL,
    description_plain TEXT,
    description_html TEXT,
    brand TEXT,
    sku TEXT,
    gtin TEXT,
    mpn TEXT,
    weight_value REAL,
    weight_unit TEXT,
    requires_shipping INTEGER,
    price_min_cents INTEGER,
    price_max_cents INTEGER,
    price_currency TEXT,
    list_price_min_cents INTEGER,
    list_price_max_cents INTEGER,
    variant_count INTEGER NOT NULL,
    available INTEGER NOT NULL,
    availability_status TEXT,
    jsonld_availability TEXT,
    total_stock INTEGER NOT NULL DEFAULT 0,
    product_options_json TEXT,
    seo_title TEXT,
    seo_description TEXT,
    meta_title TEXT,
    meta_description TEXT,
    og_title TEXT,
    og_description TEXT,
    og_image TEXT,
    canonical_url TEXT,
    html_lang TEXT,
    related_products_count INTEGER,
    jsonld_product TEXT,
    meta_json TEXT,
    breadcrumb_json TEXT,
    mcp_json TEXT,
    page_fetched_at TEXT,
    -- Campos DERIVADOS: parseados del bloque "Ficha tecnica" dentro de description_plain.
    -- No son atributos estructurados del sitio (variant_options esta vacio).
    size_cm TEXT,
    size_label TEXT,
    thickness_cm REAL,
    firmness TEXT,
    density_kg_m3 REAL,
    material TEXT,
    weight_supported_kg REAL,
    weight_supported_per TEXT,
    color TEXT,
    specs_json TEXT
);

CREATE TABLE variants (
    id INTEGER PRIMARY KEY,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    title TEXT,
    description_plain TEXT,
    sku TEXT,
    price_cents INTEGER,
    list_price_cents INTEGER,
    compare_at_price_cents INTEGER,
    promotional_price_cents INTEGER,
    price_currency TEXT,
    stock INTEGER,
    available INTEGER,
    status TEXT,
    is_visible INTEGER,
    contact INTEGER,
    has_promotional_price INTEGER,
    discount_percentage REAL,
    price_table_discount_amount_cents INTEGER,
    promotion_discount_amount_cents INTEGER,
    price_discount_percentage REAL,
    max_payment_discount_max_installments INTEGER,
    price_with_payment_discount_short TEXT,
    price_without_taxes TEXT,
    option0 TEXT,
    option1 TEXT,
    option2 TEXT,
    options_json TEXT,
    image_id TEXT,
    image_url TEXT,
    installments_json TEXT,
    ls_json TEXT,
    mcp_json TEXT
);

CREATE TABLE variant_options (
    variant_id INTEGER NOT NULL REFERENCES variants(id) ON DELETE CASCADE,
    name TEXT NOT NULL,
    value TEXT NOT NULL,
    PRIMARY KEY (variant_id, name, value)
);

CREATE TABLE variant_installments (
    variant_id INTEGER NOT NULL REFERENCES variants(id) ON DELETE CASCADE,
    provider TEXT NOT NULL,
    installments INTEGER NOT NULL,
    installment_value REAL,
    installment_value_cents INTEGER,
    interest REAL,
    total_value REAL,
    total_value_cents INTEGER,
    without_interests INTEGER,
    collector_is_third_party INTEGER,
    raw_json TEXT,
    PRIMARY KEY (variant_id, provider, installments)
);

CREATE TABLE product_images (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    url TEXT NOT NULL,
    width INTEGER,
    height INTEGER,
    type TEXT,
    position INTEGER,
    UNIQUE (product_id, url)
);

CREATE TABLE tags (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE
);

CREATE TABLE product_tags (
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    tag_id INTEGER NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    PRIMARY KEY (product_id, tag_id)
);

CREATE TABLE categories (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    taxonomy TEXT DEFAULT 'merchant',
    url TEXT,
    path TEXT,
    depth INTEGER,
    from_mcp INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE category_paths (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    url TEXT NOT NULL UNIQUE,
    path TEXT NOT NULL,
    name_as_shown TEXT,
    parent_category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    depth INTEGER NOT NULL,
    source TEXT
);

CREATE TABLE product_categories (
    product_id INTEGER NOT NULL REFERENCES products(id) ON DELETE CASCADE,
    category_id INTEGER NOT NULL REFERENCES categories(id) ON DELETE CASCADE,
    source TEXT NOT NULL DEFAULT 'catalog',
    category_url TEXT,
    breadcrumb_position INTEGER,
    PRIMARY KEY (product_id, category_id)
);

CREATE TABLE collection_pages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    url TEXT NOT NULL UNIQUE,
    slug TEXT,
    h1 TEXT,
    name TEXT,
    title TEXT,
    meta_description TEXT,
    seo_title TEXT,
    seo_description TEXT,
    canonical_url TEXT,
    html_lang TEXT,
    category_id INTEGER REFERENCES categories(id) ON DELETE SET NULL,
    parent_url TEXT,
    depth INTEGER,
    products_first_page INTEGER,
    first_products_json TEXT,
    breadcrumb_json TEXT,
    fetched_at TEXT
);
"""

INDEXES = """
CREATE INDEX idx_variants_product ON variants(product_id);
CREATE INDEX idx_variant_installments_variant ON variant_installments(variant_id);
CREATE INDEX idx_product_images_product ON product_images(product_id);
CREATE INDEX idx_product_tags_tag ON product_tags(tag_id);
CREATE INDEX idx_product_categories_category ON product_categories(category_id);
CREATE INDEX idx_category_paths_category ON category_paths(category_id);
CREATE INDEX idx_category_paths_parent ON category_paths(parent_category_id);
CREATE INDEX idx_collection_pages_category ON collection_pages(category_id);
CREATE INDEX idx_products_available ON products(available);
CREATE INDEX idx_products_brand ON products(brand);
CREATE INDEX idx_products_size_cm ON products(size_cm);
CREATE INDEX idx_products_weight_supported ON products(weight_supported_kg);
"""

VIEWS = """
CREATE VIEW v_products AS
SELECT p.*,
       ROUND(p.price_min_cents / 100.0, 2) AS price_min_ars,
       ROUND(p.price_max_cents / 100.0, 2) AS price_max_ars,
       ROUND(p.list_price_min_cents / 100.0, 2) AS list_price_min_ars,
       ROUND(p.list_price_max_cents / 100.0, 2) AS list_price_max_ars
FROM products p;

CREATE VIEW v_variants AS
SELECT v.id AS variant_id,
       v.product_id,
       p.title AS product_title,
       p.handle AS product_handle,
       p.url AS product_url,
       v.title AS variant_title,
       v.sku,
       v.price_cents,
       ROUND(v.price_cents / 100.0, 2) AS price_ars,
       v.list_price_cents,
       ROUND(v.list_price_cents / 100.0, 2) AS list_price_ars,
       v.stock,
       v.available,
       v.status,
       v.is_visible,
       v.contact,
       v.image_url,
       v.price_currency,
       v.price_with_payment_discount_short
FROM variants v
JOIN products p ON p.id = v.product_id;

CREATE VIEW v_product_categories AS
SELECT pc.product_id,
       p.title AS product_title,
       p.handle AS product_handle,
       pc.category_id,
       c.name AS category_name,
       pc.source,
       pc.category_url,
       pc.breadcrumb_position
FROM product_categories pc
JOIN products p ON p.id = pc.product_id
JOIN categories c ON c.id = pc.category_id;

CREATE VIEW v_product_tags AS
SELECT pt.product_id,
       p.title AS product_title,
       t.name AS tag
FROM product_tags pt
JOIN products p ON p.id = pt.product_id
JOIN tags t ON t.id = pt.tag_id;

CREATE VIEW v_category_paths AS
SELECT cp.id,
       cp.category_id,
       c.name AS category_name,
       cp.url,
       cp.path,
       cp.name_as_shown,
       cp.parent_category_id,
       pc.name AS parent_name,
       cp.depth,
       cp.source
FROM category_paths cp
JOIN categories c ON c.id = cp.category_id
LEFT JOIN categories pc ON pc.id = cp.parent_category_id;

CREATE VIEW v_variant_installments AS
SELECT vi.variant_id,
       vi.provider,
       vi.installments,
       vi.installment_value,
       vi.installment_value_cents,
       vi.interest,
       vi.total_value,
       vi.total_value_cents,
       vi.without_interests,
       vi.collector_is_third_party,
       vi.raw_json,
       v.product_id,
       p.title AS product_title,
       p.handle AS product_handle,
       v.sku
FROM variant_installments vi
JOIN variants v ON v.id = vi.variant_id
JOIN products p ON p.id = v.product_id;

CREATE VIEW v_products_flat AS
SELECT p.id,
       p.handle,
       p.url,
       p.title,
       p.brand,
       p.sku,
       p.size_cm,
       p.size_label,
       p.thickness_cm,
       p.firmness,
       p.density_kg_m3,
       p.weight_supported_kg,
       p.weight_supported_per,
       p.color,
       p.price_min_cents,
       ROUND(p.price_min_cents / 100.0, 2) AS price_min_ars,
       p.list_price_min_cents,
       ROUND(p.list_price_min_cents / 100.0, 2) AS list_price_min_ars,
       p.price_currency,
       p.available,
       p.total_stock,
       p.availability_status,
       (SELECT GROUP_CONCAT(c.name, ' | ')
          FROM product_categories pc JOIN categories c ON c.id = pc.category_id
         WHERE pc.product_id = p.id) AS categories,
       (SELECT GROUP_CONCAT(t.name, ' | ')
          FROM product_tags pt JOIN tags t ON t.id = pt.tag_id
         WHERE pt.product_id = p.id) AS tags
FROM products p;
"""


def main():
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)
    tmp_path = DB_PATH + ".tmp"
    if os.path.exists(tmp_path):
        os.remove(tmp_path)

    catalog = load_json(CATALOG)
    mcp_products = catalog["products"]
    print(f"MCP products: {len(mcp_products)}", flush=True)

    # ---- cargar paginas de producto ----
    pages = {}
    for path in glob.glob(os.path.join(PAGES_DIR, "*.json")):
        d = load_json(path)
        pages[str(d["id"])] = d
    print(f"paginas de producto cargadas: {len(pages)}", flush=True)
    missing_pages = [str(p["id"]) for p in mcp_products if str(p["id"]) not in pages]
    if missing_pages:
        print(f"ADVERTENCIA: faltan paginas para {len(missing_pages)} productos: {missing_pages[:10]}", flush=True)

    # ---- cargar paginas de categoria ----
    cat_pages = [load_json(p) for p in glob.glob(os.path.join(CATS_DIR, "*.json"))]
    print(f"paginas de categoria cargadas: {len(cat_pages)}", flush=True)

    # ---- categorias (desde MCP + breadcrumbs de productos) ----
    mcp_cat_names = set()
    cat_taxonomy = {}
    for p in mcp_products:
        for c in p.get("categories") or []:
            nm = norm_name(c.get("value"))
            if nm:
                mcp_cat_names.add(nm)
                cat_taxonomy.setdefault(nm, c.get("taxonomy") or "merchant")
    # nombres de categorias en breadcrumbs de productos (para no perder ninguna)
    product_bc_names = set()
    for pid, page in pages.items():
        for it in page.get("breadcrumb_items") or []:
            nm = norm_name(it.get("name"))
            url = it.get("url") or ""
            if not nm or nm == "Inicio" or "/productos/" in url:
                continue
            product_bc_names.add(nm)
    all_cat_names = sorted(mcp_cat_names | product_bc_names)
    cat_id = {name: i + 1 for i, name in enumerate(all_cat_names)}
    cat_rows = []
    for name in all_cat_names:
        cat_rows.append((
            cat_id[name], name, cat_taxonomy.get(name, "merchant"),
            None, None, None, 1 if name in mcp_cat_names else 0,
        ))

    # ---- category_paths desde breadcrumbs (productos + paginas de categoria) ----
    paths = {}

    def register_path(name, url, parent_name, depth, source):
        if not name or not url or name == "Inicio":
            return
        if "/productos/" in url:
            return
        cid = cat_id.get(name)
        if cid is None:
            return
        parent_id = cat_id.get(parent_name) if parent_name else None
        entry = {
            "category_id": cid,
            "url": url,
            "path": urlparse(url).path,
            "name_as_shown": name,
            "parent_category_id": parent_id,
            "depth": depth,
            "source": source,
        }
        old = paths.get(url)
        if old is None:
            paths[url] = entry
        else:
            # preferir el que tiene padre resuelto y menor depth
            if old["parent_category_id"] is None and entry["parent_category_id"] is not None:
                old["parent_category_id"] = entry["parent_category_id"]
            if entry["depth"] < old["depth"]:
                old["depth"] = entry["depth"]
            if not old["name_as_shown"] and entry["name_as_shown"]:
                old["name_as_shown"] = entry["name_as_shown"]

    def process_breadcrumb(items, source):
        prev = None
        depth = 0
        for it in items or []:
            nm = norm_name(it.get("name"))
            url = it.get("url")
            if not nm or nm == "Inicio" or "/productos/" in (url or ""):
                continue
            depth += 1
            register_path(nm, url, prev, depth, source)
            prev = nm if nm in cat_id else None

    for pid, page in pages.items():
        process_breadcrumb(page.get("breadcrumb_items") or [], "product_breadcrumb")
    for cp in cat_pages:
        process_breadcrumb(cp.get("breadcrumb_items") or [], "category_page")

    # ---- conexion ----
    conn = sqlite3.connect(tmp_path)
    conn.execute("PRAGMA foreign_keys=ON")
    conn.executescript(SCHEMA)

    with conn:
        # meta base
        # categorias
        conn.executemany(
            "INSERT INTO categories (id,name,taxonomy,url,path,depth,from_mcp) VALUES (?,?,?,?,?,?,?)",
            cat_rows)

        # category_paths
        path_rows = []
        for u, e in sorted(paths.items(), key=lambda kv: (kv[1]["depth"], kv[0])):
            path_rows.append((
                e["category_id"], e["url"], e["path"], e["name_as_shown"],
                e["parent_category_id"], e["depth"], e["source"]))
        conn.executemany(
            "INSERT INTO category_paths (category_id,url,path,name_as_shown,parent_category_id,depth,source) "
            "VALUES (?,?,?,?,?,?,?)", path_rows)

        # actualizar categories.url/path/depth cuando hay un unico path
        by_cat = {}
        for e in path_rows:
            by_cat.setdefault(e[0], []).append(e)
        for cid, ents in by_cat.items():
            if len(ents) == 1:
                e = ents[0]
                conn.execute("UPDATE categories SET url=?, path=?, depth=? WHERE id=?",
                             (e[1], e[2], e[5], cid))

        # ---- tags ----
        tag_names = sorted({norm_name(t) for p in mcp_products for t in (p.get("tags") or []) if norm_name(t)})
        tag_id = {name: i + 1 for i, name in enumerate(tag_names)}
        conn.executemany("INSERT INTO tags (id,name) VALUES (?,?)",
                         [(tag_id[n], n) for n in tag_names])

        # ---- productos, variantes, imagenes, tags, categorias ----
        prod_rows = []
        var_rows = []
        opt_rows = []
        inst_rows = []
        img_rows = []
        pt_rows = []
        pc_rows = []

        page_fetched = []
        for p in mcp_products:
            pid = int(p["id"])
            page = pages.get(str(p["id"]), {})
            parsed = page.get("parsed") or {}
            lsp = page.get("ls_product") or {}
            ls_variants = page.get("ls_variants") or []
            ls_by_id = {str(v.get("id")): v for v in ls_variants if isinstance(v, dict)}
            mcp_variants = p.get("variants") or []
            if page.get("fetched_at"):
                page_fetched.append(page["fetched_at"])

            # producto
            pr = p.get("price_range") or {}
            mn = pr.get("min") or {}
            mx = pr.get("max") or {}
            lp = p.get("list_price_range") or {}
            lmn = lp.get("min") or {}
            lmx = lp.get("max") or {}
            webpage = page.get("webpage_jsonld") or {}
            head = page.get("head") or {}
            meta = head.get("meta") or {}
            pj = page.get("product_jsonld") or {}

            brand = parsed.get("brand") or lsp.get("brand") or None
            if isinstance(brand, str):
                brand = brand.strip() or None
            weight = parsed.get("weight") or {}
            if not isinstance(weight, dict):
                weight = {}
            requires_shipping = lsp.get("requires_shipping")
            if requires_shipping is not None:
                requires_shipping = 1 if requires_shipping else 0

            avail_flags = [bool(v.get("available")) for v in ls_variants]
            available = 1 if any(avail_flags) else 0
            statuses = {(v.get("availability") or {}).get("status") for v in mcp_variants}
            statuses.discard(None)
            status = next(iter(statuses)) if len(statuses) == 1 else ("mixed" if statuses else None)
            offers = pj.get("offers") if isinstance(pj, dict) else None
            if isinstance(offers, list):
                offers = offers[0] if offers else {}
            jsonld_avail = (offers or {}).get("availability") if isinstance(offers, dict) else None
            total_stock = sum(int(v.get("stock") or 0) for v in ls_variants)
            sku = parsed.get("sku") or ((mcp_variants[0].get("sku")) if mcp_variants else None)

            # ficha tecnica embebida en la descripcion -> campos derivados
            ficha, specs = parse_specs_sheet(
                (p.get("description") or {}).get("plain"), p.get("title"))

            prod_rows.append((
                pid, p.get("handle"), p.get("url"), p.get("title"),
                (p.get("description") or {}).get("plain"),
                (p.get("description") or {}).get("html"),
                brand, sku, parsed.get("gtin"), parsed.get("mpn"),
                weight.get("value") if weight else None,
                weight.get("unit") if weight else None,
                requires_shipping,
                mn.get("amount"), mx.get("amount"), mn.get("currency"),
                lmn.get("amount"), lmx.get("amount"),
                len(mcp_variants), available, status, jsonld_avail, total_stock,
                jdump(p.get("options")) if p.get("options") else None,
                webpage.get("name"), webpage.get("description"),
                head.get("title"), meta.get("description"),
                meta.get("og:title"), meta.get("og:description"), meta.get("og:image"),
                head.get("canonical") or p.get("url"), head.get("lang"),
                len(page.get("related_products") or []),
                jdump(pj), jdump(meta), jdump(page.get("breadcrumb_items")),
                jdump(p), page.get("fetched_at"),
                # ---- derivados de la ficha tecnica ----
                specs["size_cm"], specs["size_label"], specs["thickness_cm"],
                specs["firmness"], specs["density_kg_m3"], specs["material"],
                specs["weight_supported_kg"], specs["weight_supported_per"],
                specs["color"], jdump(ficha) if ficha else None,
            ))

            # variantes
            for v in mcp_variants:
                vid = int(v["id"])
                lv = ls_by_id.get(str(v["id"])) or {}
                price_cents = lv.get("price_number_raw")
                if price_cents is None:
                    price_cents = (v.get("price") or {}).get("amount")
                list_price = v.get("list_price")
                list_cents = list_price.get("amount") if isinstance(list_price, dict) else None
                if list_cents is None:
                    list_cents = lv.get("compare_at_price_number_raw")
                compare_cents = lv.get("compare_at_price_number_raw")
                if compare_cents is None:
                    compare_cents = list_cents
                promo = lv.get("promotional_price_number")
                promo_cents = int(round(promo * 100)) if isinstance(promo, (int, float)) else None

                def cents(key):
                    val = lv.get(key)
                    return int(round(val * 100)) if isinstance(val, (int, float)) else None

                lv_copy = dict(lv)
                lv_copy.pop("installments_data_parsed", None)
                image_raw = lv.get("image")
                image_id = str(image_raw) if image_raw is not None else None
                image_url = lv.get("image_url")
                if isinstance(image_url, str) and image_url.startswith("//"):
                    image_url = "https:" + image_url
                inst_parsed = lv.get("installments_data_parsed") or {}

                var_rows.append((
                    vid, pid, v.get("title"),
                    (v.get("description") or {}).get("plain"),
                    lv.get("sku") or v.get("sku"),
                    price_cents, list_cents, compare_cents, promo_cents,
                    (v.get("price") or {}).get("currency"),
                    lv.get("stock"), 1 if lv.get("available") else 0,
                    (v.get("availability") or {}).get("status"),
                    (1 if lv.get("is_visible") else 0) if lv.get("is_visible") is not None else None,
                    (1 if lv.get("contact") else 0) if lv.get("contact") is not None else None,
                    (1 if lv.get("has_promotional_price") else 0) if lv.get("has_promotional_price") is not None else None,
                    lv.get("discount_percentage_number"),
                    cents("price_table_discount_amount_number"),
                    cents("promotion_discount_amount_number"),
                    lv.get("price_discount_percentage_number"),
                    lv.get("max_payment_discount_max_installments"),
                    lv.get("price_with_payment_discount_short"),
                    lv.get("price_without_taxes"),
                    lv.get("option0"), lv.get("option1"), lv.get("option2"),
                    jdump(v.get("options")) if v.get("options") else None,
                    image_id, image_url,
                    jdump(inst_parsed) if inst_parsed else None,
                    jdump(lv_copy), jdump(v),
                ))

                # opciones MCP
                for opt in v.get("options") or []:
                    if isinstance(opt, dict) and opt.get("name") is not None and opt.get("label") is not None:
                        opt_rows.append((vid, str(opt["name"]), str(opt["label"])))
                # opciones LS option0..2
                for i in range(3):
                    val = lv.get(f"option{i}")
                    if val not in (None, ""):
                        opt_rows.append((vid, f"option{i}", str(val)))

                # cuotas
                if isinstance(inst_parsed, dict):
                    for provider, plans in inst_parsed.items():
                        if not isinstance(plans, dict):
                            continue
                        for key, plan in plans.items():
                            try:
                                n = int(key)
                            except (TypeError, ValueError):
                                continue
                            if not isinstance(plan, dict):
                                continue
                            inst_val = plan.get("installment_value")
                            inst_cents = plan.get("installment_value_cents")
                            if inst_cents is None and isinstance(inst_val, (int, float)):
                                inst_cents = int(round(inst_val * 100))
                            total = plan.get("total_value")
                            total_cents = int(round(total * 100)) if isinstance(total, (int, float)) else None
                            inst_rows.append((
                                vid, str(provider), n,
                                inst_val, inst_cents,
                                plan.get("interest"),
                                total, total_cents,
                                None if plan.get("without_interests") is None else (1 if plan.get("without_interests") else 0),
                                None if plan.get("collector_is_third_party") is None else (1 if plan.get("collector_is_third_party") else 0),
                                jdump(plan),
                            ))

            # imagenes
            for pos, m in enumerate(p.get("media") or [], 1):
                if not isinstance(m, dict):
                    continue
                img_rows.append((pid, m.get("url"), m.get("width"), m.get("height"),
                                 m.get("type"), pos))

            # tags
            seen_tags = set()
            for t in p.get("tags") or []:
                nm = norm_name(t)
                tid = tag_id.get(nm)
                if tid and tid not in seen_tags:
                    seen_tags.add(tid)
                    pt_rows.append((pid, tid))

            # categorias
            bc_map = {}
            bc_pos = 0
            for it in page.get("breadcrumb_items") or []:
                nm = norm_name(it.get("name"))
                url = it.get("url") or ""
                if not nm or nm == "Inicio" or "/productos/" in url:
                    continue
                bc_pos += 1
                bc_map.setdefault(nm, (url, bc_pos))
            seen_cats = set()
            for c in p.get("categories") or []:
                nm = norm_name(c.get("value"))
                cid = cat_id.get(nm)
                if cid is None or cid in seen_cats:
                    continue
                seen_cats.add(cid)
                url, pos = bc_map.get(nm, (None, None))
                pc_rows.append((pid, cid, "catalog", url, pos))
            for nm, (url, pos) in bc_map.items():
                cid = cat_id.get(nm)
                if cid is None or cid in seen_cats:
                    continue
                seen_cats.add(cid)
                pc_rows.append((pid, cid, "breadcrumb", url, pos))

        print(f"insertando {len(prod_rows)} productos, {len(var_rows)} variantes, "
              f"{len(inst_rows)} cuotas, {len(img_rows)} imagenes, {len(pc_rows)} cats",
              flush=True)
        conn.executemany(
            "INSERT INTO products (id,handle,url,title,description_plain,description_html,brand,sku,gtin,mpn,"
            "weight_value,weight_unit,requires_shipping,price_min_cents,price_max_cents,price_currency,"
            "list_price_min_cents,list_price_max_cents,variant_count,available,availability_status,"
            "jsonld_availability,total_stock,product_options_json,seo_title,seo_description,meta_title,"
            "meta_description,og_title,og_description,og_image,canonical_url,html_lang,related_products_count,"
            "jsonld_product,meta_json,breadcrumb_json,mcp_json,page_fetched_at,"
            "size_cm,size_label,thickness_cm,firmness,density_kg_m3,material,"
            "weight_supported_kg,weight_supported_per,color,specs_json) "
            "VALUES (" + ",".join(["?"] * 49) + ")", prod_rows)
        conn.executemany(
            "INSERT INTO variants (id,product_id,title,description_plain,sku,price_cents,list_price_cents,"
            "compare_at_price_cents,promotional_price_cents,price_currency,stock,available,status,is_visible,"
            "contact,has_promotional_price,discount_percentage,price_table_discount_amount_cents,"
            "promotion_discount_amount_cents,price_discount_percentage,max_payment_discount_max_installments,"
            "price_with_payment_discount_short,price_without_taxes,option0,option1,option2,options_json,"
            "image_id,image_url,installments_json,ls_json,mcp_json) "
            "VALUES (" + ",".join(["?"] * 32) + ")", var_rows)
        conn.executemany(
            "INSERT OR IGNORE INTO variant_options (variant_id,name,value) VALUES (?,?,?)", opt_rows)
        conn.executemany(
            "INSERT OR REPLACE INTO variant_installments (variant_id,provider,installments,installment_value,"
            "installment_value_cents,interest,total_value,total_value_cents,without_interests,"
            "collector_is_third_party,raw_json) VALUES (?,?,?,?,?,?,?,?,?,?,?)", inst_rows)
        conn.executemany(
            "INSERT OR IGNORE INTO product_images (product_id,url,width,height,type,position) VALUES (?,?,?,?,?,?)",
            img_rows)
        conn.executemany(
            "INSERT OR IGNORE INTO product_tags (product_id,tag_id) VALUES (?,?)", pt_rows)
        conn.executemany(
            "INSERT OR IGNORE INTO product_categories (product_id,category_id,source,category_url,breadcrumb_position) "
            "VALUES (?,?,?,?,?)", pc_rows)

        # ---- collection_pages ----
        coll_rows = []
        for cp in cat_pages:
            items = cp.get("breadcrumb_items") or []
            filtered = [it for it in items if norm_name(it.get("name")) != "Inicio"]
            leaf = filtered[-1] if filtered else None
            name = norm_name(leaf.get("name")) if leaf else None
            if not name:
                name = norm_name(cp.get("h1")) or cp.get("slug")
            parent_url = filtered[-2].get("url") if len(filtered) >= 2 else None
            head = cp.get("head") or {}
            meta = head.get("meta") or {}
            wp = cp.get("webpage") or {}
            coll_rows.append((
                cp.get("url"), cp.get("slug"), cp.get("h1"), name,
                head.get("title"), meta.get("description"),
                wp.get("name"), wp.get("description"),
                head.get("canonical") or cp.get("url"), head.get("lang"),
                cat_id.get(name), parent_url, len(filtered) or None,
                cp.get("product_count_listed"),
                jdump(cp.get("first_products")), jdump(items), cp.get("fetched_at"),
            ))
        conn.executemany(
            "INSERT INTO collection_pages (url,slug,h1,name,title,meta_description,seo_title,seo_description,"
            "canonical_url,html_lang,category_id,parent_url,depth,products_first_page,first_products_json,"
            "breadcrumb_json,fetched_at) VALUES (" + ",".join(["?"] * 17) + ")", coll_rows)

        # ---- meta ----
        def scalar(sql, args=()):
            return conn.execute(sql, args).fetchone()[0]

        meta_rows = {
            "site_url": "https://hipercolchonerias.com.ar/",
            "site_name": "Hipercolchonerias Yubrin",
            "platform": "Tiendanube (Nuvemshop)",
            "store_id": "8035510",
            "currency": "ARS",
            "country": "AR",
            "language": "es-AR",
            "source_catalog": "MCP UCP https://ucp.tiendanube.com/stores/8035510/mcp (search_catalog) + /agents.md",
            "source_pages": "HTML de https://hipercolchonerias.com.ar/productos/<handle>/ (LS.variants, JSON-LD, meta)",
            "source_categories": "sitemap.xml -> paginas de categoria/coleccion",
            "catalog_total_count": str(catalog.get("total_count")),
            "products_count": str(scalar("SELECT COUNT(*) FROM products")),
            "variants_count": str(scalar("SELECT COUNT(*) FROM variants")),
            "product_images_count": str(scalar("SELECT COUNT(*) FROM product_images")),
            "tags_count": str(scalar("SELECT COUNT(*) FROM tags")),
            "product_tags_count": str(scalar("SELECT COUNT(*) FROM product_tags")),
            "categories_count": str(scalar("SELECT COUNT(*) FROM categories")),
            "category_paths_count": str(scalar("SELECT COUNT(*) FROM category_paths")),
            "product_categories_count": str(scalar("SELECT COUNT(*) FROM product_categories")),
            "collection_pages_count": str(scalar("SELECT COUNT(*) FROM collection_pages")),
            "variant_options_count": str(scalar("SELECT COUNT(*) FROM variant_options")),
            "variant_installments_count": str(scalar("SELECT COUNT(*) FROM variant_installments")),
            "available_products": str(scalar("SELECT COUNT(*) FROM products WHERE available=1")),
            "out_of_stock_products": str(scalar("SELECT COUNT(*) FROM products WHERE available=0")),
            "total_stock_units": str(scalar("SELECT COALESCE(SUM(total_stock),0) FROM products")),
            "products_without_brand": str(scalar("SELECT COUNT(*) FROM products WHERE brand IS NULL")),
            "products_without_media": str(scalar(
                "SELECT COUNT(*) FROM products p WHERE NOT EXISTS (SELECT 1 FROM product_images i WHERE i.product_id=p.id)")),
            "categories_without_path": str(scalar(
                "SELECT COUNT(*) FROM categories c WHERE NOT EXISTS (SELECT 1 FROM category_paths p WHERE p.category_id=c.id)")),
            "price_min_cents": str(scalar("SELECT MIN(price_min_cents) FROM products")),
            "price_max_cents": str(scalar("SELECT MAX(price_max_cents) FROM products")),
            "page_fetched_min_utc": min(page_fetched) if page_fetched else None,
            "page_fetched_max_utc": max(page_fetched) if page_fetched else None,
            "catalog_snapshot_mtime_utc": datetime.fromtimestamp(
                os.path.getmtime(CATALOG), timezone.utc).isoformat(timespec="seconds"),
            "built_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "scraper": "scripts/fetch_catalog.py + scripts/fetch_pages.py + scripts/fetch_categories.py + scripts/build_db.py",
        }
        conn.executemany("INSERT INTO meta (key,value) VALUES (?,?)", list(meta_rows.items()))

    # indices + vistas
    conn.executescript(INDEXES)
    conn.executescript(VIEWS)
    conn.commit()

    # validaciones
    print("integrity_check:", conn.execute("PRAGMA integrity_check").fetchone()[0])
    fk = conn.execute("PRAGMA foreign_key_check").fetchall()
    print("foreign_key_check:", "OK" if not fk else fk[:5])

    # consistencia precio producto vs variantes
    q = conn.execute("""
        SELECT COUNT(*) FROM products p
        JOIN (SELECT product_id, MIN(price_cents) mn, MAX(price_cents) mx FROM variants GROUP BY product_id) v
          ON v.product_id = p.id
        WHERE p.price_min_cents != v.mn OR p.price_max_cents != v.mx
    """).fetchone()[0]
    print("producto/variante precio inconsistente:", q)

    print("\n--- resumen ---")
    for k, v in conn.execute("SELECT key,value FROM meta ORDER BY key"):
        print(f"{k}: {v}")
    print("\n--- primeras filas v_products_flat ---")
    for row in conn.execute("SELECT id,title,brand,price_min_ars,available,total_stock,categories FROM v_products_flat LIMIT 3"):
        print(row)
    conn.close()

    os.replace(tmp_path, DB_PATH)
    print(f"\nDB creada: {DB_PATH} ({os.path.getsize(DB_PATH)/1024/1024:.1f} MB)")


if __name__ == "__main__":
    main()
