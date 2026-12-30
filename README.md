# Scraping de Hipercolchonerías Yubrin → SQLite

Datos de productos del sitio **https://hipercolchonerias.com.ar/** (Tiendanube, tienda `8035510`)
guardados en **`hipercolchonerias.db`** (SQLite 3).

- Fecha del snapshot: **2026-12-30**, 12:54–12:57 (America/Argentina/Buenos_Aires) / 15:54–15:57 UTC.
- Moneda: **ARS**. Idioma: `es-AR`.
- Productos: **658** (igual al `total_count` del catálogo y a las URLs de producto del sitemap).
- Variantes: **658** (todos los productos tienen exactamente 1 variante, sin opciones).
- Ubicación: `D:\Proyectos\scraping\hipercolchonerias.db`.

## Cómo se obtuvieron los datos

1. **Catálogo completo** — endpoint público MCP/UCP de la tienda, documentado en
   `https://hipercolchonerias.com.ar/agents.md`:
   `POST https://ucp.tiendanube.com/stores/8035510/mcp` → tool `search_catalog`
   (paginado con cursor, 50 por página, 14 páginas). Devuelve id, handle, URL, título,
   descripción (texto + HTML), categorías, rangos de precio, medios, tags y variantes.
2. **Página HTML de cada producto** (658 páginas) — para datos que el catálogo no expone:
   stock exacto, marca, peso, SKU, disponibilidad, SEO/meta tags, breadcrumbs de categoría,
   datos de cuotas y JSON-LD.
3. **Páginas de categoría/colección** (73, tomadas del `sitemap.xml`) — para nombres,
   jerarquía y metadatos de categorías/colecciones.

No se usó autenticación. Los cruces MCP vs HTML dieron **0 discrepancias** de precio,
disponibilidad, SKU, cantidad de variantes o título.

## Tablas

| Tabla | Filas | Qué contiene |
|---|---:|---|
| `products` | 658 | Ficha del producto: título, descripción HTML/texto, marca, SKU, peso, requiere envío, precios, disponible, stock total, SEO/meta, JSON-LD crudo, JSON MCP crudo, breadcrumbs + **campos derivados de la ficha técnica** (medida, espesor, firmeza, densidad, material, peso soportado, color) |
| `variants` | 658 | Variante: título, SKU, precios (normal, lista/compare-at, promocional), stock exacto, disponible, estado, visible, imagen, JSON MCP y JSON embebido `LS.variants` |
| `variant_installments` | 5.922 | Planes de cuotas por proveedor (Mercado Pago, Pagos Personalizados): cuotas, valor de cuota, interés, total |
| `variant_options` | 0 | Opciones por variante (esta tienda no usa opciones) |
| `product_images` | 1.291 | Imágenes de producto: URL, ancho, alto, tipo, posición |
| `tags` | 22 | Tags únicos |
| `product_tags` | 316 | Relación producto ↔ tag |
| `categories` | 52 | Categorías de la tienda (taxonomía `merchant`) |
| `category_paths` | 69 | URL/handle de cada categoría, categoría padre y profundidad (resuelve nombres repetidos como "1 Plaza" en Colchones vs Sommiers) |
| `product_categories` | 2.861 | Relación producto ↔ categoría; guarda la URL de la categoría si aparece en el breadcrumb del producto |
| `collection_pages` | 73 | Páginas de categoría/colección del sitemap: H1, SEO, breadcrumb, categoría asociada, productos de la primera página |
| `meta` | 35 | Metadatos del scrapeo: fuente, fecha, conteos, estadísticas |

### Convenciones

- **Precios**: almacenados en **centavos** (`price_min_cents`, `price_cents`, etc.).
  Las vistas `v_products` y `v_variants` agregan versiones en pesos: `price_min_ars`, `price_ars`, etc.
- **Booleanos**: `INTEGER` 0/1.
- **Columnas `*_json`**: JSON original para trazabilidad completa.
  - `products.mcp_json`, `products.jsonld_product`, `products.meta_json`, `products.breadcrumb_json`
  - `variants.mcp_json`, `variants.ls_json`
  - `variants.installments_json`
  - `collection_pages.first_products_json`, `collection_pages.breadcrumb_json`
- **Stock**: `variants.stock` es la cantidad exacta (de `LS.variants`); `products.total_stock` es la suma.
  `available` indica si hay stock vendible. Se verificó que `available=1` ⇔ `stock>0`.
- **Fechas**: `page_fetched_at` por producto; rango global en `meta`.
- **Peso**: `weight_value` + `weight_unit` (unidad schema.org, ej. `KGM`).
- **Campos derivados** (`size_cm`, `size_label`, `thickness_cm`, `firmness`, `density_kg_m3`,
  `material`, `weight_supported_kg`, `weight_supported_per`, `color`, `specs_json`): **no son
  atributos estructurados del sitio**. La tienda no expone opciones/atributos
  (`variant_options` = 0 filas), así que estos valores se **parsean** del bloque
  `Ficha técnica` que viene como texto dentro de `description_plain`. Se guardan en
  columnas tipadas para poder consultar/filtrar, y la ficha completa clave→valor queda en
  `specs_json`. Si un producto no tiene ficha técnica (bases, almohadas, sábanas,
  accesorios, infantiles) los campos quedan en `NULL`: **no se inventan valores**.
  - `size_cm`: medida canónica `80x190`, `140x190`, `200x200` (de `Medida`)
  - `size_label`: `1 plaza`, `1 plaza y media`, `2 plazas`, `queen size`, `king size`
  - `thickness_cm`: altura del colchón en cm (`Altura` / `Altura del colchón`); en
    "23 cm + 12 cm de patas" se toma el colchón (23)
  - `firmness`: `firme`, `blando`, `intermedia`, `extra firme`, `firmeza moderada (intermedio)`
  - `density_kg_m3`: densidad de la espuma en kg/m³ (solo si aparece en `Material`)
  - `material`: texto de `Material` (ej. "espuma de alta densidad, 30 kg/m³")
  - `weight_supported_kg` + `weight_supported_per`: "hasta 110 kg **por persona**"
  - `color`: de la clave `Color` de la ficha (24 productos) o, si falta, del título
    (bases sommier Gani: Chocolate / Gris / azul)
- **Cuotas**: `variant_installments.installment_value_cents` y `total_value_cents` en centavos;
  `interest` y valores originales en `raw_json`.
- **Datos no disponibles públicamente**: fecha de creación/edición del producto, costo interno,
  stock por depósito, ventas. No se inventaron.

## Vistas

| Vista | Descripción |
|---|---|
| `v_products` | `products` + precios en pesos (`price_min_ars`, `price_max_ars`, `list_price_min_ars`, `list_price_max_ars`) |
| `v_variants` | Variantes + título/URL del producto + `price_ars` |
| `v_products_flat` | Una fila por producto con categorías y tags concatenados + campos derivados (`size_cm`, `thickness_cm`, `firmness`, `weight_supported_kg`, `color`, …): ideal para exportar a CSV/Excel |
| `v_product_categories` | Producto ↔ categoría con nombre y URL |
| `v_product_tags` | Producto ↔ tag |
| `v_category_paths` | Categoría, URL, path, padre y profundidad |
| `v_variant_installments` | Cuotas con datos de producto y SKU (ver más abajo) |

## Consultas de ejemplo

Listar productos con precio y stock (en pesos):

```sql
SELECT id, title, brand, price_min_ars, list_price_min_ars, total_stock, available
FROM v_products
ORDER BY price_min_ars DESC;
```

Productos disponibles y más baratos:

```sql
SELECT id, title, price_min_ars, total_stock
FROM v_products
WHERE available = 1
ORDER BY price_min_ars ASC
LIMIT 20;
```

Productos sin stock:

```sql
SELECT id, title, price_min_ars
FROM v_products
WHERE available = 0
ORDER BY title;
```

Categorías con cantidad de productos:

```sql
SELECT c.name, COUNT(*) AS productos
FROM product_categories pc
JOIN categories c ON c.id = pc.category_id
GROUP BY c.id
ORDER BY productos DESC;
```

Productos de una categoría con su URL de categoría:

```sql
SELECT p.id, p.title, p.price_min_cents, pc.category_url
FROM product_categories pc
JOIN products p ON p.id = pc.product_id
JOIN categories c ON c.id = pc.category_id
WHERE c.name = 'COLCHONES'
ORDER BY p.title;
```

Detalle completo de un producto:

```sql
SELECT * FROM v_products WHERE handle = 'colchon-1-plaza-jyv-ares-espuma-80x190';
SELECT * FROM v_variants WHERE product_handle = 'colchon-1-plaza-jyv-ares-espuma-80x190';
```

Cuotas de un producto (Mercado Pago):

```sql
SELECT v.product_title, vi.provider, vi.installments,
       vi.installment_value, vi.installment_value_cents, vi.interest,
       vi.total_value, vi.without_interests
FROM variant_installments vi
JOIN variants v ON v.id = vi.variant_id
WHERE v.product_id = 360292686 AND vi.provider = 'Mercado Pago'
ORDER BY vi.installments;
```

Top marcas por cantidad de productos (marcas que faltan = NULL, ver notas):

```sql
SELECT COALESCE(brand, '(sin marca)') AS marca, COUNT(*) AS productos
FROM products
GROUP BY brand
ORDER BY productos DESC;
```

Exportar el catálogo plano:

```sql
SELECT * FROM v_products_flat;
```

Ficha técnica (campos derivados) de todos los colchones:

```sql
SELECT title, size_cm, size_label, thickness_cm, firmness,
       density_kg_m3, weight_supported_kg, material
FROM products
WHERE material IS NOT NULL
ORDER BY weight_supported_kg DESC NULLS LAST;
```

Colchones que soportan al menos 120 kg por persona:

```sql
SELECT title, size_cm, firmness, thickness_cm, weight_supported_kg
FROM products
WHERE weight_supported_kg >= 120
ORDER BY weight_supported_kg DESC, price_min_cents ASC;
```

Cuántos productos por medida y espesor:

```sql
SELECT size_cm, COUNT(*) AS productos, MIN(thickness_cm) AS esp_min, MAX(thickness_cm) AS esp_max
FROM products
WHERE size_cm IS NOT NULL
GROUP BY size_cm
ORDER BY productos DESC;
```

Ficha técnica cruda completa (tal como aparece en la descripción):

```sql
SELECT title, specs_json FROM products WHERE specs_json IS NOT NULL LIMIT 5;
-- o directamente el texto original:
SELECT title, description_plain FROM products
WHERE description_plain LIKE '%Peso soportado:%' LIMIT 5;
```

Productos de una medida concreta (usando el campo derivado, sin depender de la categoría):

```sql
SELECT title, brand, price_min_cents/100.0 AS precio_ars, total_stock, weight_supported_kg
FROM products
WHERE size_cm = '140x190' AND available = 1
ORDER BY price_min_cents;
```

## Notas sobre los datos de este snapshot

- **376 productos** disponibles y **282 sin stock**; **3.125 unidades** en total.
- **Ficha técnica**: 497 de 658 productos la traen embebida en la descripción (todos los
  colchones y varias bases). Cobertura de los campos derivados: `size_cm` 497,
  `thickness_cm` 489, `size_label` 484, `firmness` 465, `material` 464,
  `weight_supported_kg` 461, `density_kg_m3` 315, `color` 154. Los **196 productos sin
  ficha** son bases sommier, almohadas, sábanas, accesorios e infantiles: para ellos esos
  campos quedan en `NULL`.
- **Peso soportado**: 461 productos. Valores más frecuentes: 110 kg (118), 90 kg (75),
  130 kg (63), 120 kg (58), 100 kg (48), 70 kg (38), 115 kg (22), 80 kg (20), 150 kg (18).
  Siempre expresado "por persona" (un caso dice "por lado/persona").
- **Espesor**: 28 cm el más común (56 productos), seguido de 26 y 27 cm.
- **Color**: solo 24 fichas traen la clave `Color`; para las bases sommier Gani se tomó del
  título (Chocolate / Gris / azul). Los colchones no publican color.
- 28 productos sin marca en el origen (casi todos almohadas y sábanas); se guardó `NULL`.
- 8 productos sin imágenes (bases sommier "Natural Soft Olimpo"): el sitio muestra una
  imagen placeholder, por eso no se cargaron en `product_images`.
- Todos los productos tienen una sola variante y ninguna opción; igual se dejó el modelo
  `variants`/`variant_options` para soportar futuros cambios. Por eso los atributos
  (medida, espesor, firmeza, peso soportado) no existen como opciones estructuradas y se
  derivan por regex de la ficha técnica (ver más arriba).
- Los envíos y la política de devolución del JSON-LD son constantes en todo el catálogo
  (envío $0, AR, devolución 5 días, manejo/tránsito 0–1 día). Se conservan en
  `products.jsonld_product` por si cambian.
- Categorías con nombres repetidos en distintas ramas ("1 Plaza", "140x190", etc.) se
  guardan como una categoría por nombre; `category_paths` conserva las distintas URLs y su
  jerarquía. `product_categories.category_url` indica la rama exacta del producto cuando
  aparece en su breadcrumb.
- Las cuotas tienen 2 proveedores por variante: **Mercado Pago** (1, 2, 3, 6, 9, 12, 18 y 24
  cuotas) y **Pagos Personalizados** (1 cuota). Podés verificar con:
  `SELECT provider, installments, COUNT(*) FROM variant_installments GROUP BY 1,2;`
- Además de la base, se conservan los JSON originales en `raw/` (catálogo MCP, páginas de
  producto y de categoría) y el reporte de validación en `reports/validation.md`.

## Scripts

| Script | Función |
|---|---|
| `scripts/fetch_catalog.py` | Descarga el catálogo vía MCP y guarda `raw/catalog/` |
| `scripts/fetch_pages.py` | Descarga y extrae las 658 páginas de producto (reanudable) |
| `scripts/fetch_categories.py` | Descarga las 73 páginas de categoría/colección |
| `scripts/build_db.py` | Construye `hipercolchonerias.db` desde los JSON (incluye el parseo de la ficha técnica → campos derivados) |
| `scripts/validate_db.py` | Validaciones de integridad/consistencia → `reports/validation.md` |
| `scripts/run_examples.py` | Ejecuta las consultas de ejemplo → `reports/example_queries.md` |
| `scripts/export_excel.py` | Genera `hipercolchonerias.xlsx` (Excel con todos los datos, columnas en español) |

Para regenerar todo desde cero:

```powershell
chcp 65001
python scripts\fetch_catalog.py
python scripts\fetch_pages.py --workers 4
python scripts\fetch_categories.py
python scripts\build_db.py
python scripts\validate_db.py
python scripts\export_excel.py
```

Nota: `fetch_pages.py` y `fetch_categories.py` saltean archivos ya existentes; usar `--force`
para volver a bajar todo (el de categorías no tiene `--force`: borrar `raw/categories/` primero).

Los scripts de scraping, base y reportes usan solo la **biblioteca estándar de Python 3**.
La única dependencia opcional es `openpyxl`, únicamente para exportar el Excel
(si falta, `export_excel.py` usa su propio escritor). Los scripts resuelven las rutas de
forma relativa a la raíz del repo, así que se pueden ejecutar desde cualquier directorio.

## Repositorio

```
.
├── README.md
├── .gitignore / .gitattributes
├── scripts/     # scrapers, extracción, construcción y validación de la base
├── raw/         # datos crudos tal como los devolvió el sitio (catálogo MCP, páginas, categorías)
├── reports/     # validation.md + example_queries.md
├── hipercolchonerias.db   # generado, NO versionado (ver abajo)
└── hipercolchonerias.xlsx # generado, NO versionado (ver abajo)
```

`hipercolchonerias.db` **no se sube al repo** (está en `.gitignore`): es un binario de ~17 MB
que se reconstruye por completo desde `raw/` con:

```bash
python scripts/build_db.py
python scripts/validate_db.py
```

## Excel

`python scripts/export_excel.py` genera **`hipercolchonerias.xlsx`** (602 KB) con los
nombres de columna en español, encabezado en negrita, filtro y panel congelado:

| Hoja | Filas | Contenido |
|---|---:|---|
| `Productos` | 658 | Una fila por producto (33 columnas): marca, SKU, precios ARS, stock, disponible, categorías, etiquetas, SEO y los campos derivados de la ficha técnica (medida, tamaño, espesor, firmeza, densidad, material, peso soportado, color) |
| `Descripciones` | 658 | id, título, `descripción` completa (hasta 3.900 caracteres) y `ficha_técnica_json` |
| `Variantes` | 658 | ID, producto, SKU, precio ARS, precio lista, stock, disponible, visible, estado, imagen |
| `Cuotas` | 5.922 | Proveedor, cantidad de cuotas, valor de cuota, interés, total, sin interés |
| `Categorias` | 2.861 | Producto ↔ categoría con URL de la rama y posición en el breadcrumb |

Las filas llevan **altura fija (15 pt)** a propósito: si se deja que Excel auto-ajuste, una
fila con texto largo (la descripción de 3.900 caracteres) puede medir miles de puntos y la
hoja se ve **vacía** al abrirla. Por eso los textos largos viven en la hoja `Descripciones`
y no se usa `wrapText`.

El `.xlsx` también está en `.gitignore`: se regenera desde la base.
Backends del exportador:

- Si **openpyxl** está instalado (`python -m pip install openpyxl`), se usa: escribe un
  `.xlsx` estándar y es el camino recomendado (es el que se usó para el archivo actual).
- Si no está, cae a un escritor propio con `zipfile` + XML (módulo `build_workbook`), sin
  dependencias. Genera el mismo contenido (celdas numéricas reales, panel congelado,
  autofiltro, `<dimension>`), aunque sin formato de cabecera.

El script imprime qué backend usó: `— backend: openpyxl` o `— backend: stdlib (zipfile+XML)`.

Los datos crudos de `raw/` sí están versionados, por lo que la base se puede regenerar sin
volver a scrapear el sitio. Lo único ignorado además de la base y el `.xlsx` son
`__pycache__/`, `*.pyc` y archivos de entorno/credenciales (`.env`).
