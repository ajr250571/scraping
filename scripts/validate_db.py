"""Validaciones finales de la base SQLite. Genera reports/validation.md (UTF-8)."""
import json
import os
import sqlite3
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "hipercolchonerias.db")
OUT = os.path.join(ROOT, "reports")
os.makedirs(OUT, exist_ok=True)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
lines = []
errors = []


def w(s=""):
    lines.append(str(s))


def q1(sql, args=()):
    return conn.execute(sql, args).fetchone()[0]


def check(name, ok, detail=""):
    status = "OK" if ok else "ERROR"
    w(f"- [{status}] {name}" + (f" — {detail}" if detail else ""))
    if not ok:
        errors.append(f"{name}: {detail}")


w("# Validación de la base `hipercolchonerias.db`")
w()
w(f"Generado: {datetime.now(timezone.utc).isoformat(timespec='seconds')}")
w()

w("## Integridad")
w(f"- integrity_check: `{q1('PRAGMA integrity_check')}`")
_fk = conn.execute("PRAGMA foreign_key_check").fetchall()
check("foreign_key_check", not _fk, f"{len(_fk)} violaciones")

w()
w("## Conteos")
for t in ["products", "variants", "product_images", "variant_installments", "variant_options",
          "tags", "product_tags", "categories", "category_paths", "product_categories",
          "collection_pages"]:
    w(f"- {t}: {q1(f'SELECT COUNT(*) FROM {t}')}")

w()
w("## Consistencia con el origen")
catalog = json.load(open(os.path.join(ROOT, "raw", "catalog", "all_products.json"), encoding="utf-8"))
check("productos = total_count MCP", q1("SELECT COUNT(*) FROM products") == catalog["total_count"],
      f"{q1('SELECT COUNT(*) FROM products')} vs {catalog['total_count']}")
check("productos = variantes (1 var/producto en este catalogo)",
      q1("SELECT COUNT(*) FROM products") == q1("SELECT COUNT(*) FROM variants"))
dist = conn.execute("SELECT n, COUNT(*) c FROM (SELECT product_id, COUNT(*) n FROM variants GROUP BY product_id) GROUP BY n").fetchall()
check("cada producto tiene >=1 variante", all(r["n"] >= 1 for r in dist), str([(r["n"], r["c"]) for r in dist]))
check("precio producto = min/max variantes", q1("""
    SELECT COUNT(*) FROM products p
    JOIN (SELECT product_id, MIN(price_cents) mn, MAX(price_cents) mx FROM variants GROUP BY product_id) v
      ON v.product_id = p.id
    WHERE p.price_min_cents != v.mn OR p.price_max_cents != v.mx""") == 0)
check("stock/availability producto = suma/max variantes", q1("""
    SELECT COUNT(*) FROM products p
    JOIN (SELECT product_id, SUM(stock) s, MAX(available) a, COUNT(*) n FROM variants GROUP BY product_id) v
      ON v.product_id = p.id
    WHERE p.total_stock != v.s OR p.available != v.a OR p.variant_count != v.n""") == 0)
check("variantes disponibles con stock 0", q1("SELECT COUNT(*) FROM variants WHERE available=1 AND (stock IS NULL OR stock=0)") == 0,
      f"{q1('SELECT COUNT(*) FROM variants WHERE available=1 AND (stock IS NULL OR stock=0)')} casos")
check("moneda única ARS", q1("SELECT COUNT(DISTINCT price_currency) FROM products") == 1
      and q1("SELECT price_currency FROM products LIMIT 1") == "ARS")
check("todos los productos tienen categoría", q1("""
    SELECT COUNT(*) FROM products p WHERE NOT EXISTS
    (SELECT 1 FROM product_categories pc WHERE pc.product_id = p.id)""") == 0)
check("todas las categorías tienen al menos un path", q1("""
    SELECT COUNT(*) FROM categories c WHERE NOT EXISTS
    (SELECT 1 FROM category_paths cp WHERE cp.category_id = c.id)""") == 0)
check("product_images sin duplicados", q1("SELECT COUNT(*) FROM (SELECT product_id,url,COUNT(*) c FROM product_images GROUP BY product_id,url HAVING c>1)") == 0)
check("variantes sin producto huérfano", q1("SELECT COUNT(*) FROM variants v LEFT JOIN products p ON p.id=v.product_id WHERE p.id IS NULL") == 0)
check("cuotas por proveedor esperadas", q1("SELECT COUNT(DISTINCT provider) FROM variant_installments") == 2,
      str(q1("SELECT COUNT(DISTINCT provider) FROM variant_installments")))

w()
w("## Campos derivados de la ficha técnica")
w()
w("Parseados de `description_plain` (bloque *Ficha técnica*); no son atributos estructurados del sitio.")
w()
total = q1("SELECT COUNT(*) FROM products")
w("| campo | productos con valor |")
w("|---|---:|")
for col in ["size_cm", "size_label", "thickness_cm", "firmness", "density_kg_m3", "material",
            "weight_supported_kg", "weight_supported_per", "color", "specs_json"]:
    w(f"| `{col}` | {q1(f'SELECT COUNT(*) FROM products WHERE {col} IS NOT NULL')} / {total} |")
w()
n = q1("SELECT COUNT(*) FROM products WHERE description_plain LIKE '%Ficha t%' AND specs_json IS NULL")
check("specs_json presente si hay ficha técnica en la descripción", n == 0, f"{n} casos")
check("weight_supported_kg solo en productos con 'Peso soportado' en la ficha", q1("""
    SELECT COUNT(*) FROM products
    WHERE weight_supported_kg IS NOT NULL
      AND description_plain NOT LIKE '%Peso soportado:%'""") == 0)
import re as _re
_bad = [(r[0], r[1]) for r in conn.execute("SELECT id, size_cm FROM products WHERE size_cm IS NOT NULL")
        if not _re.fullmatch(r"\d{2,3}x\d{2,3}", r[1])]
check("size_cm con formato NNxNN / NNxNNN / NNNxNNN", not _bad, f"{len(_bad)} casos {_bad[:5]}")
n = q1("SELECT COUNT(*) FROM products WHERE thickness_cm IS NOT NULL AND (thickness_cm < 5 OR thickness_cm > 60)")
check("thickness_cm en rango 5..60 cm", n == 0, f"{n} casos")
w(f"- valores distintos de `color`: {q1('SELECT COUNT(DISTINCT color) FROM products')} "
  f"({q1('SELECT COUNT(*) FROM products WHERE color IS NOT NULL')} productos con color)")
w(f"- valores distintos de `firmness`: {q1('SELECT COUNT(DISTINCT firmness) FROM products')}")

w()
w("### Peso soportado (kg)")
w()
w("| kg | productos |")
w("|---:|---:|")
for r in conn.execute("SELECT weight_supported_kg, COUNT(*) c FROM products WHERE weight_supported_kg IS NOT NULL GROUP BY 1 ORDER BY 1"):
    w(f"| {r[0]:g} | {r[1]} |")

w()
w("## Estadísticas")
for k, v in conn.execute("SELECT key,value FROM meta WHERE key IN ('available_products','out_of_stock_products','total_stock_units','products_without_brand','products_without_media','price_min_cents','price_max_cents','categories_without_path') ORDER BY key"):
    w(f"- {k}: {v}")

w()
w("## Muestra: 5 productos")
w()
w("| id | título | marca | precio ARS | stock | disponible | categorías |")
w("|---|---|---|---|---|---|---|")
for r in conn.execute("""
    SELECT p.id, p.title, p.brand, ROUND(p.price_min_cents/100.0,2) price, p.total_stock, p.available,
           (SELECT GROUP_CONCAT(c.name, ' | ') FROM product_categories pc JOIN categories c ON c.id=pc.category_id WHERE pc.product_id=p.id) cats
    FROM products p ORDER BY p.id LIMIT 5"""):
    w(f"| {r['id']} | {r['title']} | {r['brand']} | {r['price']} | {r['total_stock']} | {r['available']} | {r['cats']} |")

w()
w("## Detalle de un producto (360292686)")
w("```json")
r = conn.execute("SELECT * FROM v_products WHERE id=360292686").fetchone()
d = dict(r)
for k in ("jsonld_product", "meta_json", "breadcrumb_json", "mcp_json", "description_html"):
    d.pop(k, None)
d["description_plain"] = (d.get("description_plain") or "")[:300]
w(json.dumps(d, ensure_ascii=False, indent=1))
w("")
v = dict(conn.execute("SELECT * FROM v_variants WHERE product_id=360292686").fetchone())
for k in ("ls_json", "mcp_json"):
    v.pop(k, None)
w("Variante:")
w(json.dumps(v, ensure_ascii=False, indent=1))
w("")

w()
w("## Categorías y paths (primeras 15)")
w()
w("| categoría | paths |")
w("|---|---|")
for r in conn.execute("""
    SELECT c.name, GROUP_CONCAT(cp.url, ' , ') urls, COUNT(*) n
    FROM categories c JOIN category_paths cp ON cp.category_id=c.id
    GROUP BY c.id ORDER BY c.name LIMIT 15"""):
    w(f"| {r['name']} | {r['urls']} |")

w()
w("## Resultado")
if errors:
    w(f"**{len(errors)} errores:**")
    for e in errors:
        w(f"- {e}")
else:
    w("**Todas las validaciones pasaron.**")

with open(os.path.join(OUT, "validation.md"), "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("\n".join(lines[-10:]))
print("errores:", len(errors))
conn.close()
if errors:
    raise SystemExit(1)
