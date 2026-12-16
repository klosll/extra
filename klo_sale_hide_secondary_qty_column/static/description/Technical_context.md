# KLO — Ocultar columna de cantidad secundaria en informe de venta

## Identificación del módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_sale_hide_secondary_qty_column` |
| **Nombre legible** | KLO - Sale order report hide secondary qty column |
| **Versión** | 18.0.0.1.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Sales/Sales |
| **Dependencias** | `sale`, `sale_order_secondary_unit` |
| **Ubicación** | `extra-addons/klo/extra/klo_sale_hide_secondary_qty_column/` |
| **Fecha creación** | 2026-12-14 |
| **Odoo versión** | 18.0 Community |

## Descripción funcional

Oculta siempre la columna de **cantidad secundaria** (*Second. Qty* / `secondary_uom_id`) del informe QWeb de pedido y presupuesto de venta (`sale.report_saleorder_document`).

La columna es añadida habitualmente por el módulo OCA `sale_order_secondary_unit` (u otro módulo propio/tercero que extienda el reporte de venta). Este módulo no elimina los elementos del reporte, sino que les aplica `t-if="False"` para impedir su renderizado, manteniendo intacta la estructura original de la plantilla.

## Campo(s) añadido(s) o lógica

No añade campos ni modelos Python (`models/__init__.py` solo contiene la cabecera de copyright). Toda la lógica se implementa mediante herencia QWeb.

El módulo añade el atributo `t-if="False"` a la celda de cabecera (`<th>`) y a la celda de contenido (`<td>`) de la columna de unidad secundaria:

```qweb
<th name="th_secondary_uom_id" class="text-end" groups="uom.group_uom" t-if="False">
    <span>Second. Qty</span>
</th>
<td name="td_secondary_uom_id" class="text-end" groups="uom.group_uom" t-if="False">...</td>
```

De este modo, la columna completa deja de renderizarse en el informe de venta sin modificar la plantilla base.

## Dependencias

| Módulo | Propósito |
|---|---|
| `sale` (Odoo core) | Provee la plantilla base `sale.report_saleorder_document`. |
| `sale_order_secondary_unit` (OCA) | Añade los nodos `th_secondary_uom_id` y `td_secondary_uom_id` a `sale.report_saleorder_document`; garantiza que existan antes de evaluar nuestros XPath. |

> **Nota:** La dependencia explícita sobre `sale_order_secondary_unit` (OCA) es necesaria porque, durante una actualización (`-u`), Odoo reconstruye la vista cargando todos los módulos instalados. Sin esta dependencia, nuestro módulo podía procesarse antes que `sale_order_secondary_unit` y los XPath `//th[@name='th_secondary_uom_id']` y `//td[@name='td_secondary_uom_id']` no encontraban los nodos, produciendo `ParseError: El elemento ... no puede ser localizado en la vista padre`. Con la dependencia declarada, el orden de carga queda garantizado tanto en instalación como en actualización. Si se usara otro módulo que aporte la columna, ajustar la dependencia y los XPath en consecuencia.

## Vistas modificadas

### Plantilla heredada: `sale.report_saleorder_document`

| ID de la herencia | XPath | Posición | Cambio |
|---|---|---|---|
| `klo_report_saleorder_document_hide_secondary_qty` | `//th[@name='th_secondary_uom_id']` | `attributes` | Añade `t-if="False"`. |
| `klo_report_saleorder_document_hide_secondary_qty` | `//td[@name='td_secondary_uom_id']` | `attributes` | Añade `t-if="False"`. |

**Motivo del cambio:** Ocultar visualmente la columna de cantidad secundaria en el presupuesto/pedido de venta impreso/PDF, sin afectar al cálculo ni a los datos del pedido.

## Lógica

No hay lógica Python. La herencia QWeb se aplica al renderizar el informe `sale.report_saleorder_document` (usado por presupuesto y pedido de venta). Al evaluar `t-if="False"`, Odoo omite tanto la cabecera como la celda de cada línea.

## Estructura de archivos

```
klo_sale_hide_secondary_qty_column/
├── __init__.py
├── __manifest__.py
├── models/
│   └── __init__.py
├── reports/
│   └── report_saleorder_document.xml
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

## Instalación / Actualización

```bash
# Instalar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d pgrinan_dev -i klo_sale_hide_secondary_qty_column --stop-after-init

# Actualizar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d pgrinan_dev -u klo_sale_hide_secondary_qty_column --stop-after-init
```

## Posibles adaptaciones futuras

- ~~Añadir `sale_order_secondary_unit` (u otro módulo concreto) a `depends` si se quiere garantizar el orden de carga y la existencia de la columna.~~ **RESUELTO:** `sale_order_secondary_unit` ya está declarado en `depends` junto con `sale`, por lo que el orden de carga queda garantizado y la actualización (`-u`) ya no falla por `ParseError`.
- Hacer el ocultamiento configurable por compañía o por tipo de documento en lugar de aplicarlo de forma global.
- Sustituir la condición fija `False` por un campo funcional (p. ej. `o.company_id.hide_secondary_uom_in_sale_report`) para permitir activar/desactivar el comportamiento por compañía.
- Si el módulo que añade la columna usa otros identificadores, ajustar los XPath a `//th[contains(@name,'secondary')]` y `//td[contains(@name,'secondary')]` o a los `name/id` reales del módulo instalado.

## Notas para IA / desarrollador

- **Template clave:** `sale.report_saleorder_document` (Odoo core `sale`).
- **XPath OCA referencia:** módulo `sale_order_secondary_unit` v18 define `th name="th_secondary_uom_id"` y `td name="td_secondary_uom_id"` en `report/sale_report_templates.xml`.
- **Patrón seguido:** mismo enfoque que `klo_purchase_hide_secondary_qty_column` y `klo_report_saleorder_no_taxes_column`.
- **Sin lógica Python:** no hay modelos ni tests automáticos en este módulo.
