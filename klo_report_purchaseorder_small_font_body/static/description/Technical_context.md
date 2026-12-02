# KLO — Purchase Order Report Small Font Body

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_report_purchaseorder_small_font_body` |
| **Versión** | 18.0.0.1.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Purchases |
| **Dependencias** | `purchase` |
| **Ubicación** | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_report_purchaseorder_small_font_body/` |

---

## Descripción

Reduce el tamaño de fuente del cuerpo de los informes de pedido de compra y solicitud de presupuesto para conseguir una impresión más compacta. Crea el parámetro de sistema `klo.purchaseorder_report_small_font_body` con valor `10` píxeles por defecto, modificable desde *Parámetros del sistema* sin cambiar código. También envuelve el título de ambos documentos en un elemento con la clase `.document-title` para aplicarle un tamaño proporcional.

---

## Campo(s) añadido(s)

No añade campos ni modelos. El único registro de configuración creado es:

| Modelo | Clave | Valor inicial | Comportamiento |
|---|---|---|---|
| `ir.config_parameter` | `klo.purchaseorder_report_small_font_body` | `10` | Se declara con `noupdate="1"` y `forcecreate="False"`; su valor determina el tamaño base de fuente en píxeles. |

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `purchase` | Proporciona los templates `purchase.report_purchaseorder_document` y `purchase.report_purchasequotation_document`. |

La única dependencia Odoo es `purchase`. No requiere ningún módulo KLO adicional ni dependencias OCA o externas, y puede instalarse de forma totalmente independiente.

---

## Lógica

Toda la lógica es declarativa QWeb; no hay métodos Python:

1. Antes de establecer el contexto de idioma del documento, cada template lee `klo.purchaseorder_report_small_font_body` mediante `env['ir.config_parameter'].sudo().get_param()`, usando `10` como valor de respaldo.
2. Se inyecta un bloque `<style>` que aplica:
   - `font-size: <valor>px !important` a `body, body *`.
   - `padding: 1px` a `.table th, .table td`.
   - Tamaños proporcionales para `h1` (1.5×), `h2` (1.25×) y `h3` (1.125×).
   - Fuente `'Courier New', monospace` y `line-height: 1.2` en el cuerpo.
   - Tamaño 1.5× para `.document-title` y sus descendientes.
3. En el pedido de compra, el título conserva los textos originales según `o.state`: solicitud de presupuesto en `draft`, `sent` y `to approve`; pedido de compra en `purchase` y `done`; pedido cancelado en `cancel`.
4. En la solicitud de presupuesto, el título conserva el texto original y el campo `o.name`.

---

## Vistas modificadas

### Template `purchase.report_purchaseorder_document`

Vista heredada creada: `klo_purchaseorder_report_small_font_body`.

| XPath | Posición | Acción |
|---|---|---|
| `//t[@t-set='o'][@t-value='o.with_context(lang=o.partner_id.lang)']` | `before` | Define `font_size` e inyecta el bloque CSS dinámico. |
| `//t[@t-set='layout_document_title']` | `replace` | Sustituye el título por un `<div class="document-title">` con los textos correspondientes a cada estado y `o.name`. |

### Template `purchase.report_purchasequotation_document`

Vista heredada creada: `klo_purchasequotation_report_small_font_body`.

| XPath | Posición | Acción |
|---|---|---|
| `//t[@t-set='o'][@t-value='o.with_context(lang=o.partner_id.lang)']` | `before` | Define `font_size` e inyecta el mismo bloque CSS dinámico. |
| `//t[@t-set='layout_document_title']` | `replace` | Sustituye el título por un `<div class="document-title">` con el texto de solicitud de presupuesto y `o.name`. |

---

## Estructura de archivos

```text
klo_report_purchaseorder_small_font_body/
├── .gitignore
├── __init__.py
├── __manifest__.py
├── data/
│   └── ir_config_parameter_data.xml
├── i18n/
│   └── es.po
├── models/
│   └── __init__.py
├── reports/
│   └── purchase_order_templates.xml
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

```bash
# Instalar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d pgrinan_dev -i klo_report_purchaseorder_small_font_body --stop-after-init

# Actualizar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d pgrinan_dev -u klo_report_purchaseorder_small_font_body --stop-after-init
```

---

## Posibles adaptaciones futuras

- Añadir un parámetro independiente para configurar la familia tipográfica.
- Permitir configurar por separado el tamaño del título y del cuerpo.
- Añadir pruebas de renderizado para los distintos estados y para el idioma español.
