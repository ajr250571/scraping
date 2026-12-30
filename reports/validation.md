# Validación de la base `hipercolchonerias.db`

Generado: 2026-12-30T16:36:43+00:00

## Integridad
- integrity_check: `ok`
- [OK] foreign_key_check — 0 violaciones

## Conteos
- products: 658
- variants: 658
- product_images: 1291
- variant_installments: 5922
- variant_options: 0
- tags: 22
- product_tags: 316
- categories: 52
- category_paths: 69
- product_categories: 2861
- collection_pages: 73

## Consistencia con el origen
- [OK] productos = total_count MCP — 658 vs 658
- [OK] productos = variantes (1 var/producto en este catalogo)
- [OK] cada producto tiene >=1 variante — [(1, 658)]
- [OK] precio producto = min/max variantes
- [OK] stock/availability producto = suma/max variantes
- [OK] variantes disponibles con stock 0 — 0 casos
- [OK] moneda única ARS
- [OK] todos los productos tienen categoría
- [OK] todas las categorías tienen al menos un path
- [OK] product_images sin duplicados
- [OK] variantes sin producto huérfano
- [OK] cuotas por proveedor esperadas — 2

## Campos derivados de la ficha técnica

Parseados de `description_plain` (bloque *Ficha técnica*); no son atributos estructurados del sitio.

| campo | productos con valor |
|---|---:|
| `size_cm` | 497 / 658 |
| `size_label` | 484 / 658 |
| `thickness_cm` | 489 / 658 |
| `firmness` | 465 / 658 |
| `density_kg_m3` | 315 / 658 |
| `material` | 464 / 658 |
| `weight_supported_kg` | 461 / 658 |
| `weight_supported_per` | 461 / 658 |
| `color` | 154 / 658 |
| `specs_json` | 497 / 658 |

- [OK] specs_json presente si hay ficha técnica en la descripción — 0 casos
- [OK] weight_supported_kg solo en productos con 'Peso soportado' en la ficha
- [OK] size_cm con formato NNxNN / NNxNNN / NNNxNNN — 0 casos []
- [OK] thickness_cm en rango 5..60 cm — 0 casos
- valores distintos de `color`: 9 (154 productos con color)
- valores distintos de `firmness`: 5

### Peso soportado (kg)

| kg | productos |
|---:|---:|
| 60 | 1 |
| 70 | 38 |
| 80 | 20 |
| 90 | 75 |
| 100 | 48 |
| 110 | 118 |
| 115 | 22 |
| 120 | 58 |
| 130 | 63 |
| 150 | 18 |

## Estadísticas
- available_products: 376
- categories_without_path: 0
- out_of_stock_products: 282
- price_max_cents: 324091800
- price_min_cents: 1783800
- products_without_brand: 28
- products_without_media: 8
- total_stock_units: 3125

## Muestra: 5 productos

| id | título | marca | precio ARS | stock | disponible | categorías |
|---|---|---|---|---|---|---|
| 360292686 | Colchón 1 Plaza JYV Ares Espuma 80x190 | JyV | 385563.0 | 0 | 0 | 1 Plaza | 80x190 | COLCHONES | Cyber Monday | Yubrinazo |
| 360361413 | Colchón 1 Plaza y Media JYV Ares Espuma 90x190 | JyV | 413208.0 | 17 | 1 | 1 1/2 Plaza | 90x190 | COLCHONES | Cyber Monday | Yubrinazo |
| 360366290 | Colchón 1 Plaza Natural Soft Virtus Euro Pillow Espuma 80x190 | Natural Soft | 301770.0 | 0 | 0 | 1 Plaza | 80x190 | COLCHONES | Yubrinazo |
| 360366831 | Colchón 1 Plaza y Media Natural Soft Virtus Euro Pillow Espuma 90x190 | Natural Soft | 323460.0 | 0 | 0 | 1 1/2 Plaza | 90x190 | COLCHONES | Yubrinazo |
| 360367386 | Colchón 1 Plaza y Media Natural Soft Virtus Euro Pillow Espuma 100x190 | Natural Soft | 357087.0 | 17 | 1 | 1 1/2 Plaza | 100x190 | COLCHONES | Yubrinazo |

## Detalle de un producto (360292686)
```json
{
 "id": 360292686,
 "handle": "colchon-1-plaza-jyv-ares-espuma-80x190",
 "url": "https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80x190/",
 "title": "Colchón 1 Plaza JYV Ares Espuma 80x190",
 "description_plain": "Colchón 1 plaza JYV Ares, 80x190 cm. Es un colchón firme de espuma de alta densidad de 30 kg/m³, con 28 cm de altura, que soporta hasta 110 kg por persona.\nEs colchón solo, sin la base. Imagen ilustrativa.\nFicha técnica\nMarca y modelo: JYV Ares\nMedida: 80 x 190 cm (1 plaza)\nAltura: 28 cm\nMaterial: e",
 "brand": "JyV",
 "sku": "1245",
 "gtin": null,
 "mpn": null,
 "weight_value": 11.0,
 "weight_unit": "KGM",
 "requires_shipping": 1,
 "price_min_cents": 38556300,
 "price_max_cents": 38556300,
 "price_currency": "ARS",
 "list_price_min_cents": 154225000,
 "list_price_max_cents": 154225000,
 "variant_count": 1,
 "available": 0,
 "availability_status": "out_of_stock",
 "jsonld_availability": "http://schema.org/OutOfStock",
 "total_stock": 0,
 "product_options_json": null,
 "seo_title": "Colchón 1 Plaza JYV Ares 80x190 Espuma",
 "seo_description": "Colchón 1 plaza JYV Ares 80x190: espuma de alta densidad 30 kg/m³, firme, 28 cm, hasta 110 kg por persona. Colchón solo, sin base.",
 "meta_title": "Colchón 1 Plaza JYV Ares 80x190 Espuma",
 "meta_description": "Colchón 1 plaza JYV Ares 80x190: espuma de alta densidad 30 kg/m³, firme, 28 cm, hasta 110 kg por persona. Colchón solo, sin base.",
 "og_title": "Colchón 1 Plaza JYV Ares Espuma 80x190",
 "og_description": "Colchón 1 plaza JYV Ares 80x190: espuma de alta densidad 30 kg/m³, firme, 28 cm, hasta 110 kg por persona. Colchón solo, sin base.",
 "og_image": "http://acdn-us.mitiendanube.com/stores/008/035/510/products/9-a3b721c8f54a7c5c5f17864634008023-640-0.webp",
 "canonical_url": "https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80x190/",
 "html_lang": "es-AR",
 "related_products_count": 20,
 "page_fetched_at": "2026-12-30T15:55:43+00:00",
 "size_cm": "80x190",
 "size_label": "1 plaza",
 "thickness_cm": 28.0,
 "firmness": "firme",
 "density_kg_m3": 30.0,
 "material": "espuma de alta densidad, 30 kg/m³",
 "weight_supported_kg": 110.0,
 "weight_supported_per": "persona",
 "color": null,
 "specs_json": "{\"Marca y modelo\": \"JYV Ares\", \"Medida\": \"80 x 190 cm (1 plaza)\", \"Altura\": \"28 cm\", \"Material\": \"espuma de alta densidad, 30 kg/m³\", \"Sensación\": \"firme\", \"Peso soportado\": \"hasta 110 kg por persona, aproximadamente\"}",
 "price_min_ars": 385563.0,
 "price_max_ars": 385563.0,
 "list_price_min_ars": 1542250.0,
 "list_price_max_ars": 1542250.0
}

Variante:
{
 "variant_id": 1615175723,
 "product_id": 360292686,
 "product_title": "Colchón 1 Plaza JYV Ares Espuma 80x190",
 "product_handle": "colchon-1-plaza-jyv-ares-espuma-80x190",
 "product_url": "https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80x190/",
 "variant_title": "Colchón 1 Plaza JYV Ares Espuma 80x190",
 "sku": "1245",
 "price_cents": 38556300,
 "price_ars": 385563.0,
 "list_price_cents": 154225000,
 "list_price_ars": 1542250.0,
 "stock": 0,
 "available": 0,
 "status": "out_of_stock",
 "is_visible": 1,
 "contact": 0,
 "image_url": "https://acdn-us.mitiendanube.com/stores/008/035/510/products/9-a3b721c8f54a7c5c5f17864634008023-1024-1024.webp",
 "price_currency": "ARS",
 "price_with_payment_discount_short": "$347.006,70"
}


## Categorías y paths (primeras 15)

| categoría | paths |
|---|---|
| 1 1/2 Plaza | https://hipercolchonerias.com.ar/colchones/1-1-2-plaza/ , https://hipercolchonerias.com.ar/sommiers/1-1-2-plaza1/ |
| 1 Plaza | https://hipercolchonerias.com.ar/colchones/1-plaza/ , https://hipercolchonerias.com.ar/sommiers/1-plaza1/ |
| 100x190 | https://hipercolchonerias.com.ar/yubrinazo/100x1902/ , https://hipercolchonerias.com.ar/colchones/1-1-2-plaza/100x190/ , https://hipercolchonerias.com.ar/sommiers/1-1-2-plaza1/100x1901/ |
| 130x190 | https://hipercolchonerias.com.ar/colchones/2-plazas/130x190/ , https://hipercolchonerias.com.ar/sommiers/2-plazas1/130x1901/ |
| 140x190 | https://hipercolchonerias.com.ar/yubrinazo/140x1902/ , https://hipercolchonerias.com.ar/colchones/2-plazas/140x190/ , https://hipercolchonerias.com.ar/sommiers/2-plazas1/140x1901/ |
| 150x190 | https://hipercolchonerias.com.ar/colchones/2-plazas/150x190/ , https://hipercolchonerias.com.ar/sommiers/2-plazas1/150x1901/ |
| 160x190 | https://hipercolchonerias.com.ar/colchones/queen-size/160x190/ , https://hipercolchonerias.com.ar/sommiers/queen-size1/160x1901/ |
| 160x200 | https://hipercolchonerias.com.ar/colchones/queen-size/160x200/ , https://hipercolchonerias.com.ar/sommiers/queen-size1/160x2001/ |
| 180x200 | https://hipercolchonerias.com.ar/colchones/king-size/180x200/ , https://hipercolchonerias.com.ar/sommiers/king-size1/180x2001/ |
| 2 Plazas | https://hipercolchonerias.com.ar/colchones/2-plazas/ , https://hipercolchonerias.com.ar/sommiers/2-plazas1/ |
| 200x200 | https://hipercolchonerias.com.ar/colchones/king-size/200x200/ , https://hipercolchonerias.com.ar/sommiers/king-size1/200x2001/ |
| 80X190 | https://hipercolchonerias.com.ar/sommiers/1-plaza1/80x1901/ |
| 80x190 | https://hipercolchonerias.com.ar/colchones/1-plaza/80x190/ |
| 90x190 | https://hipercolchonerias.com.ar/colchones/1-1-2-plaza/90x190/ , https://hipercolchonerias.com.ar/sommiers/1-1-2-plaza1/90x1901/ |
| ALMOHADAS Y ACCESORIOS | https://hipercolchonerias.com.ar/almohadas-y-accesorios/ |

## Resultado
**Todas las validaciones pasaron.**
