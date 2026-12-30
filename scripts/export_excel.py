"""Genera un Excel (.xlsx) con todos los datos de hipercolchonerias.db.

Salida: hipercolchonerias.xlsx (en la raiz del repo), hojas:
  Productos    - una fila por producto (incluye los campos derivados de la ficha tecnica)
  Variantes    - una fila por variante (precio, stock, disponibilidad)
  Cuotas       - planes de cuotas por variante/proveedor
  Categorias   - producto <-> categoria con la URL de la rama

Los nombres de columnas se muestran en espanol. Solo biblioteca estandar de Python 3
(el .xlsx se arma a mano con zipfile + XML).
"""
import os
import re
import sqlite3
import zipfile
from datetime import datetime, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB = os.path.join(ROOT, "hipercolchonerias.db")
OUT = os.path.join(ROOT, "hipercolchonerias.xlsx")

# Caracteres invalidos en XML 1.0
CTRL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")

# --------------------------------------------------------------------------- hojas

SHEETS = [
    {
        "name": "Productos",
        "title": (
            "Catálogo completo: una fila por producto. Las columnas de la ficha técnica "
            "(medida, espesor, firmeza, densidad, peso soportado, color) son derivadas del "
            "texto publicado por el sitio; vacío = el producto no publica ese dato."
        ),
        "sql": """
            SELECT p.id                          AS id_producto,
                   p.title                       AS título,
                   p.brand                       AS marca,
                   p.sku                         AS sku,
                   p.handle                      AS código_url,
                   p.url                         AS url,
                   p.size_cm                       AS medida_cm,
                   p.size_label                    AS tamaño_o_plazas,
                   p.thickness_cm                  AS espesor_cm,
                   p.firmness                      AS sensación_firmeza,
                   p.density_kg_m3                 AS densidad_espuma_kg_m3,
                   p.material                      AS material,
                   p.weight_supported_kg           AS peso_soportado_kg,
                   p.weight_supported_per          AS peso_soportado_por,
                   p.color                         AS color,
                   ROUND(p.price_min_cents / 100.0, 2)  AS precio_ars,
                   ROUND(p.price_max_cents / 100.0, 2)  AS precio_max_ars,
                   ROUND(p.list_price_min_cents / 100.0, 2) AS precio_lista_ars,
                   ROUND(p.list_price_max_cents / 100.0, 2) AS precio_lista_max_ars,
                   p.price_currency                AS moneda,
                   CASE p.available WHEN 1 THEN 'Sí' ELSE 'No' END AS disponible,
                   p.total_stock                   AS stock_total,
                   p.availability_status           AS estado_disponibilidad,
                   p.weight_value                  AS peso_producto,
                   p.weight_unit                   AS peso_unidad,
                   CASE p.requires_shipping WHEN 1 THEN 'Sí' ELSE 'No' END AS requiere_envio,
                   p.variant_count                 AS cantidad_variantes,
                   (SELECT GROUP_CONCAT(c.name, ' | ')
                      FROM product_categories pc JOIN categories c ON c.id = pc.category_id
                     WHERE pc.product_id = p.id)   AS categorías,
                   (SELECT GROUP_CONCAT(t.name, ' | ')
                      FROM product_tags pt JOIN tags t ON t.id = pt.tag_id
                     WHERE pt.product_id = p.id)   AS etiquetas,
                   (SELECT COUNT(*) FROM product_images pi WHERE pi.product_id = p.id) AS cantidad_imágenes,
                   p.seo_title                    AS seo_título,
                   p.meta_description             AS seo_descripción,
                   p.page_fetched_at              AS fecha_captura
            FROM products p
            ORDER BY p.id
        """,
        "widths": {"título": 52, "categorías": 34, "material": 34, "seo_título": 30,
                   "seo_descripción": 30, "url": 44, "código_url": 40, "etiquetas": 24},
    },
    {
        "name": "Descripciones",
        "title": (
            "Textos largos (descripción completa y ficha técnica en JSON). Van en hoja aparte "
            "para que la hoja Productos quede limpia y liviana."
        ),
        "sql": """
            SELECT p.id           AS id_producto,
                   p.title        AS título,
                   p.description_plain AS descripción,
                   p.specs_json   AS ficha_técnica_json
            FROM products p
            ORDER BY p.id
        """,
        "widths": {"título": 52, "descripción": 90, "ficha_técnica_json": 60},
    },
    {
        "name": "Variantes",
        "title": "Una fila por variante. En este catálogo todos los productos tienen 1 sola variante.",
        "sql": """
            SELECT v.variant_id                  AS id_variante,
                   v.product_id                  AS id_producto,
                   v.product_title               AS producto,
                   v.product_handle              AS código_producto,
                   v.product_url                 AS url,
                   v.sku                         AS sku_variante,
                   v.variant_title               AS título_variante,
                   v.price_ars                   AS precio_ars,
                   v.list_price_ars              AS precio_lista_ars,
                   v.stock                       AS stock,
                   CASE v.available WHEN 1 THEN 'Sí' ELSE 'No' END AS disponible,
                   CASE v.is_visible WHEN 1 THEN 'Sí' ELSE 'No' END AS visible,
                   v.status                      AS estado,
                   v.price_currency              AS moneda,
                   v.image_url                   AS imagen_url
            FROM v_variants v
            ORDER BY v.variant_id
        """,
        "widths": {"producto": 52, "url": 44, "código_producto": 40, "imagen_url": 44},
    },
    {
        "name": "Cuotas",
        "title": "Planes de cuotas por variante y proveedor (Mercado Pago / Pagos Personalizados).",
        "sql": """
            SELECT vi.product_id                 AS id_producto,
                   vi.product_title              AS producto,
                   vi.sku                        AS sku_variante,
                   vi.provider                   AS proveedor,
                   vi.installments               AS cantidad_cuotas,
                   ROUND(vi.installment_value, 2)        AS valor_cuota_ars,
                   vi.interest                   AS interés,
                   ROUND(vi.total_value, 2)      AS total_ars,
                   CASE vi.without_interests WHEN 1 THEN 'Sí' ELSE 'No' END AS sin_interés
            FROM v_variant_installments vi
            ORDER BY vi.product_id, vi.provider, vi.installments
        """,
        "widths": {"producto": 52},
    },
    {
        "name": "Categorias",
        "title": "Relación producto ↔ categoría (la URL indica la rama exacta del breadcrumb).",
        "sql": """
            SELECT product_id                    AS id_producto,
                   product_title                 AS producto,
                   product_handle                AS código_producto,
                   category_name                 AS categoría,
                   category_url                  AS url_categoría,
                   source                        AS origen,
                   breadcrumb_position           AS posición_breadcrumb
            FROM v_product_categories
            ORDER BY product_id, categoría
        """,
        "widths": {"producto": 52, "código_producto": 40, "url_categoría": 52},
    },
]


# --------------------------------------------------------------------------- xlsx helpers

def esc(v):
    s = "" if v is None else str(v)
    s = CTRL_RE.sub("", s).replace("\t", " ")
    return (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def col_letter(idx):
    """1 -> A, 26 -> Z, 27 -> AA."""
    out = ""
    while idx:
        idx, rem = divmod(idx - 1, 26)
        out = chr(65 + rem) + out
    return out


def cell_xml(ref, value, style=None):
    s = f' s="{style}"' if style else ""
    if value is None or value == "":
        return f'<c r="{ref}"{s}/>'
    if isinstance(value, bool):
        value = "Sí" if value else "No"
    if isinstance(value, (int, float)):
        return f'<c r="{ref}"{s}><v>{value!r}</v></c>'
    return f'<c r="{ref}"{s} t="inlineStr"><is><t xml:space="preserve">{esc(value)}</t></is></c>'


def sheet_xml(header, rows, widths, wrap=None):
    wrap_cols = set()  # sin wrap: con texto largo Excel auto-ajusta la altura y la hoja se ve vacia
    ncols = len(header)
    last_col = col_letter(ncols)
    dim = f"A1:{last_col}{len(rows) + 1}"
    cols = "".join(
        f'<col min="{i}" max="{i}" width="{widths.get(h, 18)}" customWidth="1"/>'
        for i, h in enumerate(header, 1)
    )
    out = [
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>',
        '<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">',
        f'<dimension ref="{dim}"/>',
        '<sheetViews><sheetView tabSelected="1" workbookViewId="0">'
        '<pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
        '<selection pane="bottomLeft" activeCell="A2" sqref="A2"/>'
        "</sheetView></sheetViews>",
        '<sheetFormatPr defaultRowHeight="15"/>',
        "<cols>" + cols + "</cols>",
        "<sheetData>",
    ]
    out.append(
        '<row r="1">' + "".join(cell_xml(f"{col_letter(i)}1", h, style=1)
                                for i, h in enumerate(header, 1)) + "</row>"
    )
    for r, row in enumerate(rows, 2):
        cells = "".join(
            cell_xml(f"{col_letter(i)}{r}", v, style=2 if i in wrap_cols else None)
            for i, v in enumerate(row, 1)
        )
        out.append(f'<row r="{r}">{cells}</row>')
    out.append("</sheetData>")
    out.append(f'<autoFilter ref="A1:{last_col}{max(len(rows), 1) + 1}"/>')
    out.append("</worksheet>")
    return "".join(out)


CONTENT_TYPES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
{sheets}
</Types>"""

RELS = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
</Relationships>"""

STYLES = """<?xml version="1.0" encoding="UTF-8" standalone="yes"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
<fonts count="2">
<font><sz val="11"/><name val="Calibri"/></font>
<font><b/><sz val="11"/><name val="Calibri"/></font>
</fonts>
<fills count="2">
<fill><patternFill patternType="none"/></fill>
<fill><patternFill patternType="gray125"/></fill>
</fills>
<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
<cellXfs count="3">
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
<xf numFmtId="0" fontId="1" fillId="0" borderId="0" xfId="0" applyFont="1"/>
<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>
</cellXfs>
<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
</styleSheet>"""


def build_workbook(out_path, sheets):
    """sheets: lista de (name, header, rows, widths, wrap)."""
    n = len(sheets)
    types = "".join(
        f'<Override PartName="/xl/worksheets/sheet{i}.xml" '
        f'ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
        for i in range(1, n + 1)
    )
    wb_sheets = "".join(
        f'<sheet name="{esc(name)}" sheetId="{i}" r:id="rId{i}"/>'
        for i, (name, *_rest) in enumerate(sheets, 1)
    )
    workbook = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" '
        'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">'
        '<bookViews><workbookView/></bookViews>'
        f"<sheets>{wb_sheets}</sheets></workbook>"
    )
    wb_rels_items = "".join(
        f'<Relationship Id="rId{i}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" '
        f'Target="worksheets/sheet{i}.xml"/>'
        for i in range(1, n + 1)
    )
    wb_rels_items += (
        f'<Relationship Id="rId{n + 1}" '
        'Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" '
        'Target="styles.xml"/>'
    )
    wb_rels = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f"{wb_rels_items}</Relationships>"
    )
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CONTENT_TYPES.format(sheets=types))
        z.writestr("_rels/.rels", RELS)
        z.writestr("xl/workbook.xml", workbook)
        z.writestr("xl/_rels/workbook.xml.rels", wb_rels)
        z.writestr("xl/styles.xml", STYLES)
        for i, (name, header, rows, widths, wrap) in enumerate(sheets, 1):
            z.writestr(f"xl/worksheets/sheet{i}.xml", sheet_xml(header, rows, widths, wrap))


# --------------------------------------------------------------------------- backend openpyxl

def build_with_openpyxl(out_path, sheets):
    """Escribe el .xlsx con openpyxl (formato estándar, seguro para Excel).

    Devuelve True si openpyxl está instalado; si no, se usa el escritor propio.
    """
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
        from openpyxl.utils import get_column_letter
    except ImportError:
        return False

    wb = Workbook()
    wb.remove(wb.active)
    bold = Font(bold=True)
    for name, header, rows, widths, wrap_cols in sheets:
        ws = wb.create_sheet(title=name)
        ws.append(header)
        for c in ws[1]:
            c.font = bold
        for i, h in enumerate(header, 1):
            ws.column_dimensions[get_column_letter(i)].width = widths.get(h, 18)
        for row in rows:
            ws.append(list(row))
        last_col = get_column_letter(len(header))
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = f"A1:{last_col}{len(rows) + 1}"
        # Altura de fila EXPLICITA: sin esto Excel auto-ajusta la altura de las filas que
        # tienen texto largo y una fila puede ocupar miles de puntos -> la hoja se ve vacía
        # (era el bug de la hoja Productos, que traía la descripción de hasta 3.900 chars).
        for r in range(1, len(rows) + 2):
            ws.row_dimensions[r].height = 15
    wb.save(out_path)
    return True


# --------------------------------------------------------------------------- main

def main():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    built = []
    for spec in SHEETS:
        cur = conn.execute(spec["sql"])
        header = [d[0] for d in cur.description]
        rows = [tuple(r) for r in cur.fetchall()]
        built.append((spec["name"], header, rows, spec.get("widths") or {}, spec.get("wrap")))
        print(f"{spec['name']}: {len(rows)} filas x {len(header)} columnas", flush=True)
    conn.close()

    if os.path.exists(OUT):
        os.remove(OUT)
    ok = build_with_openpyxl(OUT, built)
    backend = "openpyxl" if ok else "stdlib (zipfile+XML)"
    if not ok:
        build_workbook(OUT, built)
    size = os.path.getsize(OUT)
    print(f"\nExcel creado: {OUT} ({size / 1024:.0f} KB) — backend: {backend}")
    print("Generado:", datetime.now(timezone.utc).isoformat(timespec="seconds"))


if __name__ == "__main__":
    main()
