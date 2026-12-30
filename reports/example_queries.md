# Consultas de ejemplo sobre `hipercolchonerias.db`

## Productos más caros

```sql
SELECT id, title, brand, price_min_ars, list_price_min_ars, total_stock, available
FROM v_products ORDER BY price_min_ars DESC
```

| id | title | brand | price_min_ars | list_price_min_ars | total_stock | available |
|---|---|---|---|---|---|---|
| 386389794 | Colchón y Sommier King Size Piero Montreaux Pillow Resortes Pocket 180x200 | Piero | 3240918.0 | 10803061.0 | 2 | 1 |
| 374637680 | Colchón y Sommier King Size Piero Legrand II Pillow Top Resortes Pocket 200x200 | Piero | 3234812.0 | 10782705.0 | 0 | 0 |
| 390873600 | Colchón King Size Piero Dream Fit Foam Espuma 200x200 | Piero | 3215579.0 | 10718595.0 | 1 | 1 |
| 374637704 | Colchón y Sommier King Size Piero Montreaux Resortes Pocket 200x200 | Piero | 2951812.0 | 9839372.0 | 4 | 1 |
| 390869982 | Colchón Queen Size Piero Dream Fit Foam Espuma 160x200 | Piero | 2825668.0 | 9418893.0 | 1 | 1 |
| 374637675 | Colchón y Sommier Queen Size Piero Legrand II Pillow Top Resortes Pocket 160x200 | Piero | 2809897.0 | 9366324.0 | 0 | 0 |
| 374637700 | Colchón y Sommier King Size Piero Montreaux Resortes Pocket 180x200 | Piero | 2757037.0 | 9190124.0 | 0 | 0 |
| 390759049 | Colchón King Size Piero Montreaux Pillow Resortes Pocket 180x200 | Piero | 2644637.0 | 8815457.0 | 2 | 1 |
| 368072086 | Colchón King Size Piero Legrand II Pillow Top Resortes Pocket 200x200 | Piero | 2628078.0 | 8760261.0 | 1 | 1 |
| 374637696 | Colchón y Sommier Queen Size Piero Montreaux Resortes Pocket 160x200 | Piero | 2573279.0 | 8577596.0 | 0 | 0 |

_... y 648 filas más_

## Productos disponibles más baratos

```sql
SELECT id, title, price_min_ars, total_stock
FROM v_products WHERE available = 1 ORDER BY price_min_ars ASC
```

| id | title | price_min_ars | total_stock |
|---|---|---|---|
| 374639353 | Toallon Infantil Algodon Disney Princesas | 17838.0 | 19 |
| 374638355 | Almohada SUAVEGOM Calma 70x40 | 28945.0 | 13 |
| 374639329 | Cubrecolchón Supless 1 Plaza 80x190 | 37202.0 | 5 |
| 374638434 | Almohada Cherie Capullos 70x40 | 38225.0 | 25 |
| 374638468 | Almohada Dubella 70x40 | 39190.0 | 78 |
| 374638551 | Almohada FiberBall Nativa 80x40 | 39319.0 | 18 |
| 374638542 | Almohada FiberBall Nativa 70x50 | 39916.0 | 26 |
| 374638528 | Almohada Duvetina con Alma 70x40 | 40438.0 | 45 |
| 374638517 | Almohada Duvet 70x40 | 42087.0 | 27 |
| 374638498 | Almohada Dubella 80x40 | 44785.0 | 50 |

_... y 366 filas más_

## Productos sin stock

```sql
SELECT id, title, price_min_ars
FROM v_products WHERE available = 0 ORDER BY title
```

| id | title | price_min_ars |
|---|---|---|
| 374638365 | Almohada Alma 70x40 | 58316.0 |
| 374638375 | Almohada Alma 70x44 | 65604.0 |
| 374638416 | Almohada Cervical Fiber Ball Viscoelastica Sense Air 60x40 | 77555.0 |
| 374638423 | Almohada Cervical Sensorial King 58x38 | 83791.0 |
| 374638311 | Almohada Fiberball Sense Air Americana 61x35x15 | 77766.0 |
| 374638317 | Almohada Fiberball Sense Air Tradicional 61x40x14 | 79920.0 |
| 374638321 | Almohada Fiberball Sensitive Max 62x43x17 | 81282.0 |
| 374638327 | Almohada Fiberball Sensitive Plain 63x35x15 | 69303.0 |
| 374638334 | Almohada Fiberball Sensitive Standard 61x40x14 | 71983.0 |
| 374638344 | Almohada Sensorial Americana 70x40 | 117244.0 |

_... y 272 filas más_

## Categorías con cantidad de productos

```sql
SELECT c.name, COUNT(*) AS productos
FROM product_categories pc
JOIN categories c ON c.id = pc.category_id
GROUP BY c.id ORDER BY productos DESC
```

| name | productos |
|---|---|
| COLCHONES | 285 |
| SOMMIERS | 222 |
| Yubrinazo | 185 |
| 2 Plazas | 151 |
| ALMOHADAS Y ACCESORIOS | 151 |
| Piero | 124 |
| Para cupon | 119 |
| 140x190 | 114 |
| 1 1/2 Plaza | 108 |
| Cyber Monday | 99 |

_... y 42 filas más_

## Productos de la categoría COLCHONES

```sql
SELECT p.id, p.title, p.price_min_cents, pc.category_url
FROM product_categories pc
JOIN products p ON p.id = pc.product_id
JOIN categories c ON c.id = pc.category_id
WHERE c.name = 'COLCHONES'
ORDER BY p.title
```

| id | title | price_min_cents | category_url |
|---|---|---|---|
| 389692114 | Colchón 1 Plaza Cannon Doral Resortes Continuos 80x190 | 61302900 | https://hipercolchonerias.com.ar/colchones/ |
| 368071818 | Colchón 1 Plaza Cannon Exclusive Euro Pillow 80x190 | 55477100 | https://hipercolchonerias.com.ar/colchones/ |
| 368071858 | Colchón 1 Plaza Cannon Lujo Espuma 80x190 | 36229600 | https://hipercolchonerias.com.ar/colchones/ |
| 368071883 | Colchón 1 Plaza Cannon Lyon Espuma 80x190 | 35830400 | https://hipercolchonerias.com.ar/colchones/ |
| 368071894 | Colchón 1 Plaza Cannon Platino Resortes 80x190 | 38412000 | https://hipercolchonerias.com.ar/colchones/ |
| 368071898 | Colchón 1 Plaza Cannon Princess Jack Espuma 80x190 | 30604400 | https://hipercolchonerias.com.ar/colchones/ |
| 368071915 | Colchón 1 Plaza Cannon Princess Jr Espuma 80x190 | 29282600 | https://hipercolchonerias.com.ar/colchones/ |
| 368071926 | Colchón 1 Plaza Cannon Renovation Espuma 80x190 | 52429000 | https://hipercolchonerias.com.ar/colchones/ |
| 368071936 | Colchón 1 Plaza Cannon Renovation Euro Pillow 80x190 | 63306100 | https://hipercolchonerias.com.ar/colchones/ |
| 368071992 | Colchón 1 Plaza Cannon Tropical Espuma 80x190 | 26521500 | https://hipercolchonerias.com.ar/colchones/ |

_... y 275 filas más_

## Detalle de un producto (v_products)

```sql
SELECT * FROM v_products
WHERE handle = 'colchon-1-plaza-jyv-ares-espuma-80x190'
```

| id | handle | url | title | description_plain | description_html | brand | sku | gtin | mpn | weight_value | weight_unit | requires_shipping | price_min_cents | price_max_cents | price_currency | list_price_min_cents | list_price_max_cents | variant_count | available | availability_status | jsonld_availability | total_stock | product_options_json | seo_title | seo_description | meta_title | meta_description | og_title | og_description | og_image | canonical_url | html_lang | related_products_count | jsonld_product | meta_json | breadcrumb_json | mcp_json | page_fetched_at | size_cm | size_label | thickness_cm | firmness | density_kg_m3 | material | weight_supported_kg | weight_supported_per | color | specs_json | price_min_ars | price_max_ars | list_price_min_ars | list_price_max_ars |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 360292686 | colchon-1-plaza-jyv-ares-espuma-80x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80... | Colchón 1 Plaza JYV Ares Espuma 80x190 | Colchón 1 plaza JYV Ares, 80x190 cm. Es un colchón firme de espuma de alta de... | <p><strong style="color:#000000">Colchón 1 plaza JYV Ares, 80x190 cm.</strong... | JyV | 1245 |  |  | 11.0 | KGM | 1 | 38556300 | 38556300 | ARS | 154225000 | 154225000 | 1 | 0 | out_of_stock | http://schema.org/OutOfStock | 0 |  | Colchón 1 Plaza JYV Ares 80x190 Espuma | Colchón 1 plaza JYV Ares 80x190: espuma de alta densidad 30 kg/m³, firme, 28 ... | Colchón 1 Plaza JYV Ares 80x190 Espuma | Colchón 1 plaza JYV Ares 80x190: espuma de alta densidad 30 kg/m³, firme, 28 ... | Colchón 1 Plaza JYV Ares Espuma 80x190 | Colchón 1 plaza JYV Ares 80x190: espuma de alta densidad 30 kg/m³, firme, 28 ... | http://acdn-us.mitiendanube.com/stores/008/035/510/products/9-a3b721c8f54a7c5... | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80... | es-AR | 20 | {"@type": "Product", "@id": "https://hipercolchonerias.com.ar/productos/colch... | {"content-type": "text/html; charset=utf-8", "x-ua-compatible": "IE=edge,chro... | [{"position": 1, "name": "Inicio", "url": "https://hipercolchonerias.com.ar"}... | {"id": "360292686", "handle": "colchon-1-plaza-jyv-ares-espuma-80x190", "url"... | 2026-12-30T15:55:43+00:00 | 80x190 | 1 plaza | 28.0 | firme | 30.0 | espuma de alta densidad, 30 kg/m³ | 110.0 | persona |  | {"Marca y modelo": "JYV Ares", "Medida": "80 x 190 cm (1 plaza)", "Altura": "... | 385563.0 | 385563.0 | 1542250.0 | 1542250.0 |

## Su variante (v_variants)

```sql
SELECT * FROM v_variants
WHERE product_handle = 'colchon-1-plaza-jyv-ares-espuma-80x190'
```

| variant_id | product_id | product_title | product_handle | product_url | variant_title | sku | price_cents | price_ars | list_price_cents | list_price_ars | stock | available | status | is_visible | contact | image_url | price_currency | price_with_payment_discount_short |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1615175723 | 360292686 | Colchón 1 Plaza JYV Ares Espuma 80x190 | colchon-1-plaza-jyv-ares-espuma-80x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80... | Colchón 1 Plaza JYV Ares Espuma 80x190 | 1245 | 38556300 | 385563.0 | 154225000 | 1542250.0 | 0 | 0 | out_of_stock | 1 | 0 | https://acdn-us.mitiendanube.com/stores/008/035/510/products/9-a3b721c8f54a7c... | ARS | $347.006,70 |

## Cuotas Mercado Pago de un producto

```sql
SELECT product_title, provider, installments, installment_value,
       installment_value_cents, interest, total_value, without_interests
FROM v_variant_installments
WHERE product_id = 360292686 AND provider = 'Mercado Pago'
ORDER BY installments
```

| product_title | provider | installments | installment_value | installment_value_cents | interest | total_value | without_interests |
|---|---|---|---|---|---|---|---|
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 1 | 385563.0 | 38556300 | 0.0 | 385563.0 | 1 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 2 | 192781.5 | 19278150 | 0.0 | 385563.0 | 1 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 3 | 128521.0 | 12852100 | 0.0 | 385563.0 | 1 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 6 | 64260.5 | 6426050 | 0.0 | 385563.0 | 1 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 9 | 42840.33 | 4284033 | 0.0 | 385563.0 | 1 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 12 | 32130.25 | 3213025 | 0.0 | 385563.0 | 1 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 18 | 38742.66 | 3874266 | 0.8087 | 697367.8 | 0 |
| Colchón 1 Plaza JYV Ares Espuma 80x190 | Mercado Pago | 24 | 34056.46 | 3405646 | 1.1199 | 817355.0 | 0 |

## Marcas por cantidad de productos

```sql
SELECT COALESCE(brand, '(sin marca)') AS marca, COUNT(*) AS productos
FROM products GROUP BY brand ORDER BY productos DESC
```

| marca | productos |
|---|---|
| Piero | 131 |
| Cannon | 89 |
| Natural Soft | 68 |
| Gani | 61 |
| Suavestar | 56 |
| Saluma | 51 |
| JyV | 43 |
| Suavegom | 41 |
| (sin marca) | 28 |
| Kavanagh | 21 |

_... y 12 filas más_

## Proveedores y planes de cuotas

```sql
SELECT provider, installments, COUNT(*) AS variantes
FROM variant_installments GROUP BY provider, installments ORDER BY provider, installments
```

| provider | installments | variantes |
|---|---|---|
| Mercado Pago | 1 | 658 |
| Mercado Pago | 2 | 658 |
| Mercado Pago | 3 | 658 |
| Mercado Pago | 6 | 658 |
| Mercado Pago | 9 | 658 |
| Mercado Pago | 12 | 658 |
| Mercado Pago | 18 | 658 |
| Mercado Pago | 24 | 658 |
| Pagos Personalizados | 1 | 658 |

## Vista plana

```sql
SELECT * FROM v_products_flat
```

| id | handle | url | title | brand | sku | size_cm | size_label | thickness_cm | firmness | density_kg_m3 | weight_supported_kg | weight_supported_per | color | price_min_cents | price_min_ars | list_price_min_cents | list_price_min_ars | price_currency | available | total_stock | availability_status | categories | tags |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 360292686 | colchon-1-plaza-jyv-ares-espuma-80x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-jyv-ares-espuma-80... | Colchón 1 Plaza JYV Ares Espuma 80x190 | JyV | 1245 | 80x190 | 1 plaza | 28.0 | firme | 30.0 | 110.0 | persona |  | 38556300 | 385563.0 | 154225000 | 1542250.0 | ARS | 0 | 0 | out_of_stock | 1 Plaza \| 80x190 \| COLCHONES \| Cyber Monday \| Yubrinazo | JyV \| colchon \| espuma \| firmeza \| soporte |
| 360361413 | colchon-1-plaza-y-media-jyv-ares-espuma-90x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-y-media-jyv-ares-e... | Colchón 1 Plaza y Media JYV Ares Espuma 90x190 | JyV | 1246 | 90x190 | 1 plaza y media | 28.0 | firme | 30.0 | 110.0 | persona |  | 41320800 | 413208.0 | 165283000 | 1652830.0 | ARS | 1 | 17 | in_stock | 1 1/2 Plaza \| 90x190 \| COLCHONES \| Cyber Monday \| Yubrinazo | JyV \| alta \| colchon \| espuma \| firmeza |
| 360366290 | colchon-1-plaza-natural-soft-virtus-euro-pillow-espuma-80x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-natural-soft-virtu... | Colchón 1 Plaza Natural Soft Virtus Euro Pillow Espuma 80x190 | Natural Soft | 1200 | 80x190 | 1 plaza | 26.0 | firme | 26.0 | 90.0 | persona | natural | 30177000 | 301770.0 | 120708000 | 1207080.0 | ARS | 0 | 0 | out_of_stock | 1 Plaza \| 80x190 \| COLCHONES \| Yubrinazo | colchon \| confort \| espuma \| natural \| soporte |
| 360366831 | colchon-1-plaza-y-media-natural-soft-virtus-euro-pillow-espuma-90x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-y-media-natural-so... | Colchón 1 Plaza y Media Natural Soft Virtus Euro Pillow Espuma 90x190 | Natural Soft | 1202 | 90x190 | 1 plaza y media | 26.0 | firme | 26.0 | 90.0 | persona | natural | 32346000 | 323460.0 | 129383800 | 1293838.0 | ARS | 0 | 0 | out_of_stock | 1 1/2 Plaza \| 90x190 \| COLCHONES \| Yubrinazo | confort \| espuma \| natural \| soporte \| virtus |
| 360367386 | colchon-1-plaza-y-media-natural-soft-virtus-euro-pillow-espuma-100x190 | https://hipercolchonerias.com.ar/productos/colchon-1-plaza-y-media-natural-so... | Colchón 1 Plaza y Media Natural Soft Virtus Euro Pillow Espuma 100x190 | Natural Soft | 1203 | 100x190 | 1 plaza y media | 26.0 | firme | 26.0 | 90.0 | persona | natural | 35708700 | 357087.0 | 142834900 | 1428349.0 | ARS | 1 | 17 | in_stock | 1 1/2 Plaza \| 100x190 \| COLCHONES \| Yubrinazo | confort \| espuma \| natural \| soporte \| virtus |

_... y 653 filas más_

## Ficha técnica derivada: colchones por peso soportado

```sql
SELECT title, size_cm, size_label, thickness_cm, firmness,
       density_kg_m3, weight_supported_kg, weight_supported_per
FROM products
WHERE weight_supported_kg IS NOT NULL
ORDER BY weight_supported_kg DESC, price_min_cents ASC
```

| title | size_cm | size_label | thickness_cm | firmness | density_kg_m3 | weight_supported_kg | weight_supported_per |
|---|---|---|---|---|---|---|---|
| Colchón 1 Plaza y Media Natural Soft Select Espuma 100x190 | 100x190 | 1 plaza y media | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón 2 Plazas Natural Soft Select Espuma 140x190 | 140x190 | 2 plazas | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón 2 Plazas JYV Hefesto Espuma 140x190 | 140x190 | 2 plazas | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón y Sommier 1 Plaza y Media Natural Soft Select Espuma 100x190 | 100x190 | 1 plaza y media | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón Queen Size Natural Soft Select Espuma 160x200 | 160x200 | queen size | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón Queen Size JYV Hefesto Espuma 160x200 | 160x200 | queen size | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón y Sommier 2 Plazas Natural Soft Select Espuma 140x190 | 140x190 | 2 plazas | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón y Sommier 2 Plazas JYV Hefesto Espuma 140x190 | 140x190 | 2 plazas | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón King Size Natural Soft Select Espuma 180x200 | 180x200 | king size | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón King Size JYV Hefesto Espuma 180x200 | 180x200 | king size | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón King Size Natural Soft Select Espuma 200x200 | 200x200 | king size | 28.0 | firme | 36.0 | 150.0 | persona |
| Colchón King Size JYV Hefesto Espuma 200x200 | 200x200 | king size | 28.0 | firme | 36.0 | 150.0 | persona |

_... y 449 filas más_

## Peso soportado: distribución

```sql
SELECT weight_supported_kg AS kg_soportados, COUNT(*) AS productos
FROM products WHERE weight_supported_kg IS NOT NULL
GROUP BY weight_supported_kg ORDER BY weight_supported_kg DESC
```

| kg_soportados | productos |
|---|---|
| 150.0 | 18 |
| 130.0 | 63 |
| 120.0 | 58 |
| 115.0 | 22 |
| 110.0 | 118 |
| 100.0 | 48 |
| 90.0 | 75 |
| 80.0 | 20 |
| 70.0 | 38 |
| 60.0 | 1 |

## Medidas y espesores

```sql
SELECT size_cm, COUNT(*) AS productos,
       MIN(thickness_cm) AS espesor_min_cm, MAX(thickness_cm) AS espesor_max_cm
FROM products WHERE size_cm IS NOT NULL
GROUP BY size_cm ORDER BY productos DESC
```

| size_cm | productos | espesor_min_cm | espesor_max_cm |
|---|---|---|---|
| 140x190 | 118 | 20.0 | 35.0 |
| 100x190 | 75 | 18.0 | 35.0 |
| 80x190 | 73 | 14.0 | 33.0 |
| 160x200 | 51 | 23.0 | 35.0 |
| 200x200 | 44 | 25.0 | 35.0 |
| 90x190 | 41 | 18.0 | 29.0 |
| 180x200 | 38 | 25.0 | 35.0 |
| 130x190 | 29 | 18.0 | 29.0 |
| 150x190 | 12 | 21.0 | 29.0 |
| 80x200 | 4 | 21.0 | 21.0 |

_... y 6 filas más_

## Sensación (firmeza) por cantidad de productos

```sql
SELECT firmness, COUNT(*) AS productos
FROM products WHERE firmness IS NOT NULL
GROUP BY firmness ORDER BY productos DESC
```

| firmness | productos |
|---|---|
| firme | 331 |
| blando | 65 |
| intermedia | 45 |
| extra firme | 13 |
| firmeza moderada (intermedio) | 11 |

## Ficha técnica cruda (specs_json) de un colchón

```sql
SELECT title, specs_json FROM products
WHERE handle = 'colchon-1-plaza-jyv-ares-espuma-80x190'
```

| title | specs_json |
|---|---|
| Colchón 1 Plaza JYV Ares Espuma 80x190 | {"Marca y modelo": "JYV Ares", "Medida": "80 x 190 cm (1 plaza)", "Altura": "... |

## Metadatos del scrapeo

```sql
SELECT key, value FROM meta ORDER BY key
```

| key | value |
|---|---|
| available_products | 376 |
| built_at_utc | 2026-12-30T16:38:23+00:00 |
| catalog_snapshot_mtime_utc | 2026-12-30T15:54:12+00:00 |
| catalog_total_count | 658 |
| categories_count | 52 |
| categories_without_path | 0 |
| category_paths_count | 69 |
| collection_pages_count | 73 |
| country | AR |
| currency | ARS |
| language | es-AR |
| out_of_stock_products | 282 |
| page_fetched_max_utc | 2026-12-30T15:57:25+00:00 |
| page_fetched_min_utc | 2026-12-30T15:55:43+00:00 |
| platform | Tiendanube (Nuvemshop) |
| price_max_cents | 324091800 |
| price_min_cents | 1783800 |
| product_categories_count | 2861 |
| product_images_count | 1291 |
| product_tags_count | 316 |
| products_count | 658 |
| products_without_brand | 28 |
| products_without_media | 8 |
| scraper | scripts/fetch_catalog.py + scripts/fetch_pages.py + scripts/fetch_categories.... |
| site_name | Hipercolchonerias Yubrin |
| site_url | https://hipercolchonerias.com.ar/ |
| source_catalog | MCP UCP https://ucp.tiendanube.com/stores/8035510/mcp (search_catalog) + /age... |
| source_categories | sitemap.xml -> paginas de categoria/coleccion |
| source_pages | HTML de https://hipercolchonerias.com.ar/productos/<handle>/ (LS.variants, JS... |
| store_id | 8035510 |
| tags_count | 22 |
| total_stock_units | 3125 |
| variant_installments_count | 5922 |
| variant_options_count | 0 |
| variants_count | 658 |

Total filas en `meta`: **35**

