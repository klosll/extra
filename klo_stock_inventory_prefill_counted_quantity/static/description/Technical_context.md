# Technical Context — `klo_stock_inventory_prefill_counted_quantity`

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_stock_inventory_prefill_counted_quantity` |
| **Nombre** | KLO - Cantidades contadas en ajustes de inventario |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Inventory/Inventory |
| **Ubicación** | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_stock_inventory_prefill_counted_quantity/` |

---

## Descripción

Extiende el ajuste de inventario de Odoo 18 para permitir elegir cómo se inicializan las cantidades contadas al comenzar el ajuste.

El campo **Cantidades contadas** ofrece dos comportamientos:

- **Por defecto al stock disponible**: copia la cantidad teórica de cada quant en su cantidad contada.
- **Por defecto a cero**: inicializa a cero la cantidad contada de todos los quants del ajuste.

La opción por defecto es **Por defecto al stock disponible**. El módulo reproduce en Odoo 18 el comportamiento que este campo tenía en Odoo 14, sin modificar el módulo OCA ni el núcleo de Odoo.

---

## Campo(s) añadido(s)

### `klo_prefill_counted_quantity`

| Atributo | Valor |
|---|---|
| **Modelo** | `stock.inventory` |
| **Nombre técnico** | `klo_prefill_counted_quantity` |
| **Tipo** | `Selection` |
| **String (etiqueta)** | `Cantidades contadas` |
| **Valor por defecto** | `counted` |
| **Opción `counted`** | `Por defecto al stock disponible` |
| **Opción `zero`** | `Por defecto a cero` |
| **Comportamiento** | Determina el valor inicial de `stock.quant.inventory_quantity` al pasar el ajuste a `in_progress` |

El campo se muestra como un selector de tipo radio y solo es visible mientras el ajuste está en estado `draft`.

---

## Dependencias

| Módulo | Propósito | Ubicación |
|---|---|---|
| `stock_inventory` (OCA) | Proporciona el modelo `stock.inventory`, sus estados, la relación con los quants y el método `action_state_to_in_progress` | `/opt/odoo18_desarrollo/extra-addons/oca/stock-logistics-warehouse/stock_inventory/` |
| `stock_inventory_at_date` (AvanzOSC) | Pre-rellena la cantidad contada a fecha (`accounting_date`). Se declara como dependencia para garantizar el orden de MRO: la clase de este módulo debe quedar POR DEBAJO de `klo_stock_inventory_prefill_counted_quantity`, de modo que el pre-relleno "zero"/"counted" de KLO se aplique DESPUÉS del pre-relleno a fecha de ese módulo y sea el que gane. | `/opt/odoo18_desarrollo/extra-addons/klo/avz-odoo-addons/stock_inventory_at_date/` |

No se añaden dependencias externas de Python.

---

## Lógica

Se extiende `stock.inventory` mediante `_inherit`, sin crear un modelo nuevo.

El método `action_state_to_in_progress` ejecuta primero la implementación original mediante `super()`. Después, cuando los quants del ajuste ya están disponibles en `self.stock_quant_ids`, aplica la opción seleccionada:

- Si `klo_prefill_counted_quantity` vale `zero`, escribe `0` en `inventory_quantity` de todos los quants.
- Si vale `counted`, recorre los quants y copia el valor de `quantity` en `inventory_quantity` de cada uno.
- Devuelve el resultado obtenido del método original.

La operación modifica únicamente la cantidad contada (`inventory_quantity`); no altera el stock teórico (`quantity`).

### Restablecimiento manual de cantidades contadas

Se extiende también `stock.quant` con el método `action_reset_counted_quantity`. Este método establece `inventory_quantity` a `0` y `inventory_quantity_set` a `True` en todos los registros seleccionados.

La acción replica en Odoo 18 el restablecimiento que en Odoo 14 realizaba `action_reset_product_qty()` sobre líneas de `stock.inventory.line`. Como las líneas de inventario ahora son quants, la escritura se aplica sobre `stock.quant` y sobre su campo de cantidad contada, sin modificar la cantidad teórica `quantity`.

---

## Vistas modificadas

Se crea la vista heredada `view_inventory_group_form_prefill_counted_quantity` sobre:

- **Vista base**: `stock_inventory.view_inventory_group_form`.
- **Modelo**: `stock.inventory`.
- **Posición**: inmediatamente después del campo `company_id` del formulario.
- **Elemento añadido**: `klo_prefill_counted_quantity`, con `widget="radio"` e `invisible="state != 'draft'"`.

No se modifica directamente ninguna vista de OCA ni del núcleo.

### Acción de servidor para quants

Se crea la acción de servidor `model_stock_quant_action_reset_counted_quantity` (`ir.actions.server`) con la siguiente configuración:

- **Nombre**: `Establecer cantidades contadas a 0`.
- **Modelo destino y modelo de vinculación**: `stock.quant`, mediante `stock.model_stock_quant`.
- **Tipo de vista**: `list`, para actuar sobre los quants seleccionados.
- **Grupo autorizado**: `stock.group_stock_user`.
- **Código ejecutado**: `records.action_reset_counted_quantity()`.

---

## Estructura de archivos

```text
klo_stock_inventory_prefill_counted_quantity/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── stock_inventory.py       ← Campo Selection y extensión del inicio del ajuste
│   └── stock_quant.py           ← Restablecimiento de cantidades contadas
├── views/
│   ├── stock_inventory_views.xml
│   └── stock_quant_views.xml    ← Acción de servidor sobre quants
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

La base de datos indicada en `-d` debe ser la configurada en `db_name` dentro de `/opt/odoo18_desarrollo/config/odoo.conf`.

```bash
# Instalar
python /opt/odoo18_desarrollo/odoo/odoo-bin \
  -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <db_name> -i klo_stock_inventory_prefill_counted_quantity --stop-after-init

# Actualizar
python /opt/odoo18_desarrollo/odoo/odoo-bin \
  -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <db_name> -u klo_stock_inventory_prefill_counted_quantity --stop-after-init
```

Tras instalar o actualizar, debe comprobarse el arranque de un ajuste con cada una de las dos opciones y verificar las cantidades contadas resultantes.

---

## Posibles adaptaciones futuras

- Añadir un valor por defecto configurable por compañía si distintas compañías requieren comportamientos de inicio diferentes.
- Incorporar una opción que preserve las cantidades contadas ya introducidas antes de iniciar el ajuste.
- Añadir pruebas automatizadas para cubrir ambos valores del campo y ajustes sin quants.
- Si cambia la implementación de `stock_inventory`, revisar que `stock_quant_ids` siga disponible después de llamar a `super()` y que los campos de cantidad mantengan su significado.
- La dependencia de `stock_inventory_at_date` es deliberada y garantiza el orden de MRO: la clase de `klo_stock_inventory_prefill_counted_quantity` queda por encima de `stock_inventory_at_date`, por lo que su post-`super()` (escritura de `inventory_quantity`) se ejecuta al final y gana sobre el pre-relleno a fecha de ese módulo. Si en el futuro se retira o renombra `stock_inventory_at_date`, debe eliminarse esta dependencia y volver a verificar la MRO de `stock.inventory`.
