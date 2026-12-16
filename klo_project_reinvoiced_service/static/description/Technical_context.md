# Módulo

- Nombre técnico: `klo_project_reinvoiced_service`
- Nombre funcional: Proyecto KLO: línea de pedido de servicio en refacturación
- Versión: `18.0.1.0.0`
- Licencia: `AGPL-3`
- Autor: KLO Ingenieria Informatica S.L.L.

## Descripción

Módulo propio de KLO para Odoo 18 que corrige la selección automática de la línea de pedido al vincular un pedido de refacturación (`reinvoiced_sale_order_id`) en un proyecto.

En el comportamiento estándar de `sale_project`, el onchange asigna la primera línea del pedido (`order_line[0]`) sin comprobar su tipo. Si esa línea no es de servicio, al guardar el proyecto el constraint `_check_sale_line_type` de `sale_timesheet` bloquea la operación con el error:

`You cannot link a billable project to a sales order item that is not a service.`

Este módulo filtra las líneas del pedido y selecciona la primera línea cuyo producto sea de tipo servicio.

## Campo(s) añadido(s)

No añade campos nuevos. Sobrescribe comportamiento sobre campos existentes de `project.project`:

- `reinvoiced_sale_order_id` (campo estándar, usado como disparador del onchange).
- `sale_line_id` (campo estándar, asignado por el onchange).

## Dependencias

- `project`
- `sale_project`
- `sale_timesheet`

Motivo: `sale_project` define el campo `reinvoiced_sale_order_id` y el onchange original; `sale_timesheet` define el constraint de tipo de línea de servicio que provoca el bloqueo.

## Lógica

Archivo: `models/project_project.py`

- Se hereda el modelo `project.project`.
- Se sobrescribe `@api.onchange('reinvoiced_sale_order_id')` `_onchange_reinvoiced_sale_order_id`.
- Si el proyecto no tiene `sale_line_id` y el pedido seleccionado tiene líneas, se busca la primera línea con `product_id.type == 'service'`.
- Si se encuentra una línea de servicio, se asigna a `sale_line_id`.
- Si no existe ninguna línea de servicio, se asigna `sale_line_id = False` para evitar que se vincule una línea no válida y dispare el constraint de `sale_timesheet`.
- Si el proyecto ya tenía `sale_line_id`, no se modifica.

## Vistas modificadas

Ninguna. El cambio es únicamente de lógica Python (onchange).

## Estructura de archivos

```text
klo_project_reinvoiced_service/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── project_project.py
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

## Instalación / Actualización

Base de datos objetivo: `klo_dev18`.

Instalación:

```bash
python3 odoo-bin -c /etc/odoo/odoo.conf -d klo_dev18 -i klo_project_reinvoiced_service --stop-after-init
```

Actualización (tras cambios en el módulo):

```bash
python3 odoo-bin -c /etc/odoo/odoo.conf -d klo_dev18 -u klo_project_reinvoiced_service --stop-after-init
```

Nota: ajustar la ruta de `odoo-bin` y del fichero de configuración al entorno real del servidor.

## Posibles adaptaciones futuras

- Considerar también el campo `is_service` de la línea de pedido si se desea alinear la condición exactamente con la usada por `sale_timesheet` (actualmente se filtra por `product_id.type == 'service'`, que es el criterio de negocio esperado).
- Añadir tests automáticos (`tests/`) que cubran: pedido solo con productos no servicio, pedido mixto (producto + servicio), y pedido solo con servicios.
- Si se necesita priorizar una línea de servicio concreta (por ejemplo, la más reciente o una vinculada al producto configurado del proyecto), extender el filtro de selección.
