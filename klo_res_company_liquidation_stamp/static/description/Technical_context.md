# KLO — Alineación de `res.company` v14→v18

> Documento técnico orientado a IA y desarrolladores para futuros ajustes del módulo.
> Sustituye los valores entre `<...>` por los reales del entorno antes de ejecutar comandos.

---

## Módulo

| Campo | Valor |
|---|---|
| Nombre técnico | `klo_res_company_liquidation_stamp` |
| Nombre legible | KLO - Res Company Liquidation Stamp |
| Versión | `18.0.1.0.0` |
| Autor | KLO Ingenieria Informatica S.L.L. |
| Licencia | AGPL-3 |
| Categoría | Generic Modules |
| Dependencias declaradas | `base`, `batch_liquidation_report` |
| Nota | `batch_liquidation_report` aporta el template padre QWeb `report_account_move_liquidation`. `image_data_uri` es una función del núcleo Odoo (`odoo.tools.image`), no de `batch_liquidation_report`. |
| Ubicación | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_res_company_liquidation_stamp/` |
| Fecha creación | 2026-12-15 |
| Odoo | 18.0 Community |

---

## Descripción

Módulo nuevo y dedicado para replicar en Odoo 18 los campos de `res.company` que existen en Odoo 14 (`topapro_dev`) y que faltan en Odoo 18 (`proalpe_dev18`).

Define y muestra en el formulario de compañía los campos `sanitary_image`, `certificate_stamp`, `aves_de_espana_stamp` y `liquidation_stamp`. Los cuatro se sitúan en la pestaña **"Información general"**, parte inferior derecha, dentro de un grupo "Sellos y firmas". El campo `liquidation_stamp` además se imprime en el informe **Liquidation Invoice** justo después del texto `P.P.`, reproduciendo el patrón de Odoo 14.

**Importante:** este módulo define y gestiona los cuatro campos. El módulo `klo_topapro` ya no los incluye en su vista de compañía para evitar duplicados.

---

## Campo(s) añadido(s)

| Modelo | Campo | Tipo | String | Comportamiento |
|---|---|---|---|---|
| `res.company` | `sanitary_image` | `Binary` | `Sanitary Image` | Imagen libre, sin `attachment=True`. Se edita con `widget="image"`. |
| `res.company` | `certificate_stamp` | `Binary` | `Certificate Stamp` | Imagen libre, sin `attachment=True`. Se edita con `widget="image"`. |
| `res.company` | `aves_de_espana_stamp` | `Binary` | `Aves de España Stamp` | Imagen libre, sin `attachment=True`. Se edita con `widget="image"`. |
| `res.company` | `liquidation_stamp` | `Binary` | `Liquidation Stamp` | Imagen libre (sin `attachment=True`), sin `copy=False` explícito para conservar el comportamiento de la definición v14. Se edita con `widget="image"`. |

**Archivo:** `models/res_company.py`  
**Herencia:** `_inherit = "res.company"` (no crea un modelo nuevo).

No se añaden ni sobrescriben métodos Python.

---

## Dependencias

| Módulo | Uso |
|---|---|
| `base` | Única dependencia declarada en `__manifest__.py`, según la especificación recibida. Aporta `res.company` y `base.view_company_form`. |
| `batch_liquidation_report` | Aporta el template padre QWeb `report_account_move_liquidation`. Declarado en `depends` de `__manifest__.py`. Ruta: `/opt/odoo18_desarrollo/extra-addons/klo/avz-odoo-addons/batch_liquidation_report/`. `image_data_uri` es del núcleo Odoo (`odoo.tools.image`). |

> `batch_liquidation_report` debe estar instalado en la base antes de instalar este módulo, ya que el informe hereda su template padre QWeb.

---

## Lógica

1. `models/res_company.py` registra `sanitary_image`, `certificate_stamp`, `aves_de_espana_stamp` y `liquidation_stamp` en `res.company` mediante `_inherit`.
2. `views/res_company_view.xml` hereda `base.view_company_form` y sitúa los cuatro campos dentro de un grupo "Sellos y firmas" en la parte inferior derecha de la pestaña "Información general" (`page[@name='general_info']`), con `widget="image"` y `class="float-left oe_avatar"`.
3. `report/liquidation_account_move_report.xml` hereda el template QWeb de liquidación e inserta, tras el nodo `<strong>P.P</strong>`, un `<div>` condicionado a `o.company_id.liquidation_stamp` que renderiza la imagen con `image_data_uri(...)` y altura máxima de 100 px.

No hay código Python adicional, computaciones ni disparadores.

---

## Vistas modificadas

| Tipo | ID heredad o template padre | ID propio | Archivo | Cambio |
|---|---|---|---|---|
| Vista formulario | `base.view_company_form` | `klo_res_company_liquidation_stamp_view_company_form` | `views/res_company_view.xml` | Añade un grupo "Sellos y firmas" con `sanitary_image`, `certificate_stamp`, `aves_de_espana_stamp` y `liquidation_stamp` en la parte inferior derecha de "Información general" (`page[@name='general_info']`), con `widget="image"` y `class="float-left oe_avatar"`. Sintaxis Odoo 17+: sin `attrs=` ni `states=`. |
| Template QWeb | `batch_liquidation_report.report_account_move_liquidation` | `klo_res_company_liquidation_stamp_report_account_move_liquidation` | `report/liquidation_account_move_report.xml` | Inserta la imagen del sello tras `//div[@id='sign']/div[@name='sign']/strong[text()='P.P']`, con `position="after"`. |

Los IDs propios son únicos para evitar colisiones con `klo_liquidation_stamp_invoice_report`, módulo existente que aporta el mismo campo y un patrón de informe equivalente. Si ambos módulos están instalados, el campo aparecerá dos veces en el formulario y el sello dos veces en el informe; en ese caso debe uninstallarse uno de los dos.

---

## Estructura de archivos

```
klo_res_company_liquidation_stamp/
├── __init__.py                     ← from . import models
├── __manifest__.py                 ← Metadatos y lista de datos a cargar
├── models/
│   ├── __init__.py                 ← from . import res_company
│   └── res_company.py              ← Campo liquidation_stamp en res.company
├── views/
│   └── res_company_view.xml        ← Hereda base.view_company_form
├── report/
│   └── liquidation_account_move_report.xml  ← Hereda el QWeb de liquidación
├── static/
│   └── description/
│       ├── icon.png                ← Icono compartido KLO (_templates)
│       └── Technical_context.md    ← Este documento
└── i18n/
    └── es.po                       ← Traducciones al español
```

---

## Instalación / Actualización

La base activa se lee siempre de `db_name` en `/opt/odoo18_desarrollo/config/odoo.conf`; no se fija en este documento.

```bash
# Instalación
/home/manolo/.local/bin/uv run /opt/odoo18_desarrollo/uv/.venv/bin/python3 \
    /opt/odoo18_desarrollo/odoo/odoo-bin \
    -c /opt/odoo18_desarrollo/config/odoo.conf \
    -d <nombre_base_datos> \
    -i klo_res_company_liquidation_stamp \
    --stop-after-init

# Actualización
/home/manolo/.local/bin/uv run /opt/odoo18_desarrollo/uv/.venv/bin/python3 \
    /opt/odoo18_desarrollo/odoo/odoo-bin \
    -c /opt/odoo18_desarrollo/config/odoo.conf \
    -d <nombre_base_datos> \
    -u klo_res_company_liquidation_stamp \
    --stop-after-init
```

---

## Posibles adaptaciones futuras

- Verificar que `batch_liquidation_report` esté instalado antes de instalar este módulo.
- Si se decide dar de baja `klo_liquidation_stamp_invoice_report`, migrar sus datos antes de desinstalarlo para no perder las imágenes ya cargadas en `res.company.liquidation_stamp`.
- Ajustar el estilo del sello (`max-height: 100px;`) si el paperformat de la liquidación cambia.
- Revisar el XPath si `batch_liquidation_report` modifica el bloque `#sign` o el texto `P.P`.
- Añadir `attachment=True` al campo `Binary` si se requiere almacenamiento en el filestore con URL propia.
