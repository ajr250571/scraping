"""Ejecuta consultas de ejemplo contra la DB y guarda reports/example_queries.md."""
import os
import sqlite3

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "hipercolchonerias.db")
OUT = os.path.join(ROOT, "reports", "example_queries.md")
os.makedirs(os.path.dirname(OUT), exist_ok=True)

conn = sqlite3.connect(DB)
conn.row_factory = sqlite3.Row
lines = ["# Consultas de ejemplo sobre `hipercolchonerias.db`", ""]


def run(title, sql, args=(), limit=10):
    rows = conn.execute(sql, args).fetchall()
    lines.append(f"## {title}")
    lines.append("")
    lines.append("```sql")
    lines.append(sql.strip())
    lines.append("```")
    lines.append("")
    if not rows:
        lines.append("_(sin resultados)_")
        lines.append("")
        return
    cols = rows[0].keys()
    lines.append("| " + " | ".join(cols) + " |")
    lines.append("|" + "|".join(["---"] * len(cols)) + "|")
    for r in rows[:limit]:
        vals = []
        for c in cols:
            v = r[c]
            s = "" if v is None else str(v)
            s = s.replace("|", "\\|").replace("\n", " ")
            if len(s) > 80:
                s = s[:77] + "..."
            vals.append(s)
        lines.append("| " + " | ".join(vals) + " |")
    lines.append("")
    if len(rows) > limit:
        lines.append(f"_... y {len(rows) - limit} filas más_")
        lines.append("")


run("Productos más caros", """
SELECT id, title, brand, price_min_ars, list_price_min_ars, total_stock, available
FROM v_products ORDER BY price_min_ars DESC
""")
run("Productos disponibles más baratos", """
SELECT id, title, price_min_ars, total_stock
FROM v_products WHERE available = 1 ORDER BY price_min_ars ASC
""")
run("Productos sin stock", """
SELECT id, title, price_min_ars
FROM v_products WHERE available = 0 ORDER BY title
""")
run("Categorías con cantidad de productos", """
SELECT c.name, COUNT(*) AS productos
FROM product_categories pc
JOIN categories c ON c.id = pc.category_id
GROUP BY c.id ORDER BY productos DESC
""")
run("Productos de la categoría COLCHONES", """
SELECT p.id, p.title, p.price_min_cents, pc.category_url
FROM product_categories pc
JOIN products p ON p.id = pc.product_id
JOIN categories c ON c.id = pc.category_id
WHERE c.name = 'COLCHONES'
ORDER BY p.title
""")
run("Detalle de un producto (v_products)", """
SELECT * FROM v_products
WHERE handle = 'colchon-1-plaza-jyv-ares-espuma-80x190'
""")
run("Su variante (v_variants)", """
SELECT * FROM v_variants
WHERE product_handle = 'colchon-1-plaza-jyv-ares-espuma-80x190'
""")
run("Cuotas Mercado Pago de un producto", """
SELECT product_title, provider, installments, installment_value,
       installment_value_cents, interest, total_value, without_interests
FROM v_variant_installments
WHERE product_id = 360292686 AND provider = 'Mercado Pago'
ORDER BY installments
""")
run("Marcas por cantidad de productos", """
SELECT COALESCE(brand, '(sin marca)') AS marca, COUNT(*) AS productos
FROM products GROUP BY brand ORDER BY productos DESC
""")
run("Proveedores y planes de cuotas", """
SELECT provider, installments, COUNT(*) AS variantes
FROM variant_installments GROUP BY provider, installments ORDER BY provider, installments
""")
run("Vista plana", """
SELECT * FROM v_products_flat
""", limit=5)
run("Ficha técnica derivada: colchones por peso soportado", """
SELECT title, size_cm, size_label, thickness_cm, firmness,
       density_kg_m3, weight_supported_kg, weight_supported_per
FROM products
WHERE weight_supported_kg IS NOT NULL
ORDER BY weight_supported_kg DESC, price_min_cents ASC
""", limit=12)
run("Peso soportado: distribución", """
SELECT weight_supported_kg AS kg_soportados, COUNT(*) AS productos
FROM products WHERE weight_supported_kg IS NOT NULL
GROUP BY weight_supported_kg ORDER BY weight_supported_kg DESC
""")
run("Medidas y espesores", """
SELECT size_cm, COUNT(*) AS productos,
       MIN(thickness_cm) AS espesor_min_cm, MAX(thickness_cm) AS espesor_max_cm
FROM products WHERE size_cm IS NOT NULL
GROUP BY size_cm ORDER BY productos DESC
""")
run("Sensación (firmeza) por cantidad de productos", """
SELECT firmness, COUNT(*) AS productos
FROM products WHERE firmness IS NOT NULL
GROUP BY firmness ORDER BY productos DESC
""")
run("Ficha técnica cruda (specs_json) de un colchón", """
SELECT title, specs_json FROM products
WHERE handle = 'colchon-1-plaza-jyv-ares-espuma-80x190'
""")
run("Metadatos del scrapeo", """
SELECT key, value FROM meta ORDER BY key
""", limit=50)

meta_count = conn.execute("SELECT COUNT(*) FROM meta").fetchone()[0]
lines.append(f"Total filas en `meta`: **{meta_count}**")
lines.append("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(lines) + "\n")

print("meta rows:", meta_count)
print("reporte:", OUT)
# verificacion rapida de las principales consultas
print("v_products:", conn.execute("SELECT COUNT(*) FROM v_products").fetchone()[0])
print("v_variant_installments:", conn.execute("SELECT COUNT(*) FROM v_variant_installments").fetchone()[0])
print("v_products_flat:", conn.execute("SELECT COUNT(*) FROM v_products_flat").fetchone()[0])
conn.close()
