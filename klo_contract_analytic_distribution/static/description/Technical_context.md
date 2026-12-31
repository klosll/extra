# KLO — Distribución analítica en líneas de contrato

---

## Identificación del módulo

| Campo | Valor |
|-------|-------|
| Nombre técnico | `klo_contract_analytic_distribution` |
| Nombre legible | KLO - Distribución analítica en líneas de contrato |
| Versión | `18.0.1.0.0` |
| Autor | KLO Ingenieria Informatica S.L.L. |
| Licencia | AGPL-3 |
| Categoría | `Contract Management` |
| Dependencias | `contract`, `analytic` |
| Ubicación | `extra-addons/klo/extra/klo_contract_analytic_distribution` |
| Fecha de creación | `2026-12-30` |
| Versión de Odoo | 18.0 Community |

---

## Descripción funcional

El widget `analytic_distribution` obtiene los planes que debe mostrar mediante
`account.analytic.plan.get_relevant_plans()`. Cuando la aplicabilidad por defecto de
los planes es **No disponible**, las vistas del módulo OCA `contract` no fuerzan una
aplicabilidad y el widget puede mostrar el mensaje «No se encontraron planes
analíticos».

Este módulo añade la opción `{'force_applicability': 'optional'}` al campo
`analytic_distribution` en las vistas de líneas de contrato. Así, el widget fuerza la
aplicabilidad opcional y permite seleccionar la distribución analítica sin modificar
la configuración de los planes ni añadir validaciones o lógica de negocio.

---

## Vistas modificadas

| Vista heredada | Localización del campo |
|----------------|------------------------|
| `contract.contract_line_form_view` | `//field[@name='analytic_distribution']` |
| `contract.contract_line_tree_view` | `//field[@name='analytic_distribution']` |
| `contract.contract_line_report_tree_view` | `//field[@name='analytic_distribution']` |
| `contract.contract_contract_form_view` | `//field[@name='contract_line_fixed_ids']/list//field[@name='analytic_distribution']` |
| `contract.contract_contract_form_view` | `//field[@name='contract_line_ids']/list//field[@name='analytic_distribution']` |

Las cinco localizaciones reciben el atributo
`options="{'force_applicability': 'optional'}"`. El formulario de contrato se hereda
en un único registro con dos XPath independientes para las listas de líneas fijas y
recurrentes.

---

## Estructura de archivos

```
klo_contract_analytic_distribution/
├── __init__.py
├── __manifest__.py
├── views/
│   └── contract_views.xml
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

No se añaden campos, modelos ni métodos Python.

---

## Instalación / Actualización

El nombre de la base de datos se obtiene del parámetro `db_name` del fichero de
configuración de Odoo.

```bash
python odoo-bin -d <db_name> -i klo_contract_analytic_distribution --stop-after-init
```

Para actualizaciones posteriores:

```bash
python odoo-bin -d <db_name> -u klo_contract_analytic_distribution --stop-after-init
```

---

## Posibles adaptaciones futuras

- Revisar estas herencias si una versión posterior de OCA `contract` incorpora la
  opción `force_applicability` de forma nativa.
- Extender el mismo criterio a otras vistas de contrato únicamente si aparecen nuevas
  localizaciones del widget `analytic_distribution`.

---

## Historial de cambios

| Versión | Fecha | Descripción del cambio |
|---------|-------|------------------------|
| 18.0.1.0.0 | 2026-12-30 | Versión inicial. Fuerza la aplicabilidad opcional del widget en las cinco localizaciones de las vistas de contrato. |

---

## Sobre KLO

**KLO Ingeniería Informática S.L.L.**
Especialistas en personalización e implantación de Odoo ERP.
[www.klo.es](https://www.klo.es)
