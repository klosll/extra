# Technical Context — `klo_route_picking_no_backorder`

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_route_picking_no_backorder` |
| **Nombre legible** | KLO - Albarán de ruta sin entrega parcial |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Inventory/Inventory |
| **Dependencias** | `stock` |
| **Ubicación** | `extra-addons/klo/extra/klo_route_picking_no_backorder/` |
| **Fecha creación** | 2026-12-10 |
| **Odoo versión** | 18.0 Community |

---

## Descripción

Corrige el **Requisito 1** del flujo "Albarán de carga" de los pedidos de venta de
tipo ruta (camión): al validar un albarán de ruta no debe aparecer el wizard
`stock.backorder.confirmation` ("¿Crear entrega parcial?").

En Odoo 18, `stock.picking.button_validate()` decide el backorder con el campo
`stock.picking.type.create_backorder` (`ask`/`always`/`never`, default **`ask`**).
Con `'ask'`, si hay movimientos parciales se lanza el wizard. Este módulo fija
`create_backorder = 'never'` en todos los tipos de picking de ruta (cuyo nombre
contiene "Camion"/"Camión"), de modo que la validación se hace con
`cancel_backorder=True`: cancela el remanente automáticamente sin preguntar.

> **Nota:** el **Requisito 2** (conservar las líneas nuevas del pedido / no
> eliminarlas) NO se aborda en esta versión del módulo. El trazado fino posterior
> confirmó que `sale.order.button_confirm_pickings()` itera `self.picking_ids`
> (pickings del pedido con `sale_id` relleno), y todos sus `stock.move` ya tienen
> `sale_line_id`; el picking de carga no está en ese conjunto (tiene `sale_id` NULL).
> La corrección de la eliminación de líneas se determinará tras la reproducción.

---

## Estructura de archivos

```
klo_route_picking_no_backorder/
├── __init__.py
├── __manifest__.py
├── hooks.py                       # post_init_hook: fija create_backorder='never'
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Modelos afectados

Ninguno. El módulo no sobrescribe ningún método ni añade campos; solo ejecuta un
`post_init_hook` que escribe un valor en el campo de configuración existente
`stock.picking.type.create_backorder`.

---

## Campo(s) añadido(s)

N/A (el módulo no añade campos a ningún modelo).

---

## Vistas modificadas

N/A (el módulo no modifica vistas).

---

## Posibles adaptaciones futuras

- Si en el futuro se quiere limitar el alcance a ciertas compañías o excluir
  algún tipo de picking concreto, basta con ajustar el filtro SQL/dominio del
  `post_init_hook` (por ejemplo, añadir `AND company_id = <id>` o excluir por
  `code`).
- El `post_init_hook` solo se ejecuta al **instalar** el módulo (`-i`), no al
  actualizarlo (`-u`). Si se crean nuevos tipos de ruta después de la instalación
  y se quiere volver a aplicar `create_backorder='never'`, habrá que desinstalar
  y reinstalar, o ejecutar el hook manualmente.

---

## Lógica (hooks)

### `hooks.py::post_init_hook(env)`

- Ejecuta SQL sobre `stock_picking_type` filtrando por `name::text ILIKE '%camion%'`
  o `'%camión%'` (campo traducible almacenado como jsonb).
- Escribe `create_backorder = 'never'` en los ~137 tipos de ruta (Carga/Expedicion/
  Descarga/Devolución camión).
- Efecto: `stock.picking.button_validate()` (línea 1457 del core) valida esos
  pickings con `cancel_backorder=True`, sin wizard y cancelando el remanente.

---

## Comportamiento esperado

| Situación | Resultado |
|---|---|
| Validar albarán de ruta con movimientos parciales | NO aparece el wizard; se valida cancelando el remanente |
| Tipos de picking que no son de ruta | Sin cambios (mantienen su `create_backorder`) |

---

## Dependencias técnicas internas

- `stock` — aporta el modelo `stock.picking.type` y el campo `create_backorder`.

---

## Notas para IA / desarrollador

- **Campo clave:** `stock.picking.type.create_backorder` — `'never'` evita el wizard
  de entrega parcial en Odoo 18.
- **Consideraciones:**
  - El hook usa SQL sobre la columna jsonb `name` (campo traducible).
  - No se modifica el core ni los módulos OCA/avz: solo `post_init_hook`.
  - La firma del hook en Odoo 18 es `post_init_hook(env)` (no `cr, registry`).
  - **No se sobrescribe `sale.order.button_confirm_pickings`**: sobrescribirlo sin
    `super()` rompería la cadena MRO (regresión en `custom_p`, 
    `sale_order_confirm_multicompany` y `sale_order_confirm_usability`).

---

## Instalación y actualización

```bash
/home/manolo/.local/bin/uv run /opt/odoo18_desarrollo/uv/.venv/bin/python3 \
    /opt/odoo18_desarrollo/odoo/odoo-bin \
    -c /opt/odoo18_desarrollo/config/odoo.conf \
    -d <db_name> \
    -i klo_route_picking_no_backorder \
    --stop-after-init
```

---

## Historial de cambios

| Versión | Fecha | Descripción del cambio |
|---|---|---|
| 18.0.1.0.0 | 2026-12-10 | Versión inicial (solo `create_backorder='never'`) |

---

## Sobre KLO

**KLO Ingeniería Informática S.L.L.**
Especialistas en personalización e implantación de Odoo ERP.
[www.klo.es](https://www.klo.es)
