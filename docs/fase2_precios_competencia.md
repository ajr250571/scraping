# Fase 2 — Vigilancia de precios de la competencia (propuesta)

Estado: **propuesta de segunda etapa**, no implementada ni ofrecida al cliente.
Se deja documentada para que la fase 1 (precio web propio vs precio de la app) ya haya
nacido preparada y no haga falta migrar datos cuando se decida encararla.

## Punto de partida que deja la fase 1

- Tablas `web.precio_captura` y `web.producto_precio`, con `fuente` en la captura
  (hoy siempre `'tiendanube'`). El histórico de precios es genérico: sirve para cualquier
  origen de precio sin cambiar el modelo.
- Pantalla **Catálogos → Precio web** (`frontend/src/modules/catalogos/components/PreciosWebTab.tsx`)
  con comparación por SKU (vínculo ya existente `web.producto_articulo`) e histórico.
- De cada producto web ya se tienen los atributos derivados de la ficha técnica
  (`size_cm`, `size_label`, `firmness`, `density_kg_m3`, `thickness_cm`, `material`,
  `weight_supported_kg`, `marca`), que son la base del matching de la fase 2.

## Qué agrega la fase 2

Traer precios públicos de **otras tiendas** (competencia) y compararlos con el precio propio
y con la app. La parte fácil es el scraping; **el problema real es el matching de productos**:
un competidor no comparte nuestro SKU.

### Fuentes candidatas (evaluar por competidor)

| Fuente | Cómo | Notas |
|---|---|---|
| Tiendas Tiendanube (`*.tiendanube.com` o con `/agents.md`) | API pública MCP/UCP, igual que la tienda propia (`search_catalog`) | La opción más limpia y estable; muchas colchonerías argentinas están en Tiendanube |
| MercadoLibre | API pública de ítems / búsqueda | El precio es de un vendedor puntual: define si se toma el mínimo, la mediana o un vendedor oficial |
| Otras tiendas (HTML) | Scraping con requests/Playwright | Más frágil (anti-bot, cambios de HTML); última opción y acotado |

Cuidados generales: respetar `robots.txt`, usar rate limit bajo, identificar el user-agent,
no scrapear datos personales ni endpoints privados, y no revender ni publicar los datos
recolectados. Monitorear precios públicos para uso interno es una práctica normal, pero la
información **no puede usarse para coordinar precios con competidores**.

### Alcance recomendado para arrancar (piloto)

- 2 o 3 competidores concretos.
- ~50 productos propios de mayor rotación (no el catálogo completo).
- Snapshot diario o semanal; alertas sólo cuando hay cambio de precio.

## Modelo de datos propuesto (esquema `mercado`)

- `mercado.competidor` — id, nombre, url_base, fuente (`tiendanube` | `mercadolibre` | `html`),
  activo.
- `mercado.producto_competidor` — competidor_id, id_externo, sku_competidor, titulo, url,
  marca y atributos derivados (`size_cm`, `firmness`, `density_kg_m3`, `material`, …),
  última vez visto.
- `mercado.equivalencia` — producto_competidor_id ↔ `catalogo.articulo.id`, método
  (`atributos` | `manual`), confianza, revisado_por; **el match manual manda**.
- `mercado.precio` — captura_id (reusando `web.precio_captura` con `fuente` del competidor,
  o una captura propia del esquema `mercado`), producto_competidor_id, precio, precio_lista,
  disponible, moneda. Histórico append-only.

Alternativa más económica: extender `web.producto_precio` con un `producto_competidor_id`
nullable y usar `web.precio_captura.fuente = 'competidor:<nombre>'`. Decidir al arrancar
según cuántos competidores se sumen.

## Matching de productos (la parte crítica)

Reglas por atributos ya disponibles:

1. Filtro duro por `size_cm` (medida) y tipo (colchón / sommier / almohada / cubrecolchón).
2. Puntuación por `firmness`, `density_kg_m3`, `thickness_cm`, `weight_supported_kg`,
   `material` y marca/modelo en el título.
3. Umbral de confianza; lo dudoso queda como candidato para revisión manual en pantalla.
4. Guardar siempre el método y quién lo confirmó (`equivalencia`): el scraping cambia, el
   match revisado no.

Sin un matching confiable el reporte de competencia no sirve, por más scraper que haya.

## Reporte y pantalla

- Por artículo: mi precio (lista elegida) vs precio del competidor equivalente; mediana o
  mínimo del mercado; diferencia $ y %; marca de "estoy 15% arriba".
- Alertas: cambio de precio propio/competidor, promos (precio lista / descuento),
  faltantes de stock del competidor.
- Pantalla nueva (o pestaña dentro de Precio web) con filtros por competidor, categoría y
  estado de matching; revisión de equivalencias pendientes.

## Esfuerzo estimado

- Scraping + normalización de 2 fuentes (Tiendanube + ML): bajo/medio.
- Matching por atributos + pantalla de revisión manual: **medio/alto** (la mayor parte).
- Alertas y reporting: bajo, una vez que el matching existe.

## Criterios para arrancar

- Definir competidores y categoría prioritaria (colchones / sommiers).
- Validar con el usuario el tratamiento legal de la información (uso interno).
- Aprobar el esquema de equivalencias y el flujo de revisión manual antes de codificar.
