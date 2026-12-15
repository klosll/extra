# Technical Context — `klo_report_saleorder_no_payment_term`

## Módulo
| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_report_saleorder_no_payment_term` |
| **Nombre legible** | KLO - Informe de pedido de venta sin condiciones de pago |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Sales/Sales |
| **Ubicación** | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_report_saleorder_no_payment_term/` |

---

## Descripción

El informe de pedido de venta estándar de Odoo (`sale.report_saleorder_document`) muestra en su pie la nota del plazo de pago (`doc.payment_term_id.note`), identificada en la impresión como **Condiciones de pago**.

Este módulo **oculta esa nota** tanto en el informe **Presupuesto** (Quotation) como en el informe **Pedido** (Sale Order), ya que ambos utilizan el mismo template QWeb en Odoo 18. No modifica el modelo de datos ni añade campos: actúa exclusivamente sobre el template del informe.

El cambio afecta únicamente al párrafo de `payment_term_id.note`. Se conservan sin alteraciones la nota del pedido (`doc.note`, identificada como `order_note`) y la observación de la posición fiscal (`fiscal_position_remark`). Tampoco se modifica el plazo de pago asignado al pedido ni su funcionamiento comercial o contable.

---

## Campo(s) añadido(s)

No aplica. El módulo no añade ni modifica campos de ningún modelo.

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `sale` (núcleo Odoo) | Provee el template QWeb `sale.report_saleorder_document` que este módulo hereda |

---

## Lógica

No hay lógica Python. El módulo es puramente declarativo (XML):

- Se hereda una única vez el template `sale.report_saleorder_document`, compartido por los informes de presupuesto y pedido de venta.
- Mediante un `xpath` se localiza el elemento `p` cuya condición es `not is_html_empty(doc.payment_term_id.note)`.
- Se sustituye el valor de esa condición por `False` mediante `position="attributes"`, de modo que el párrafo y su contenido no se renderizan.

La vista padre define el bloque así (en `addons/sale/report/ir_actions_report_templates.xml`):

```xml
<div>
    <span t-field="doc.note" t-attf-style="#{'text-align:justify;text-justify:inter-word;' if doc.company_id.terms_type != 'html' else ''}" name="order_note"/>
    <p t-if="not is_html_empty(doc.payment_term_id.note)">
        <span t-field="doc.payment_term_id.note">The payment should also be transmitted with love</span>
    </p>
    <div class="oe_structure"/>
    <p t-if="doc.fiscal_position_id and not is_html_empty(doc.fiscal_position_id.sudo().note)"
        id="fiscal_position_remark">
        <strong>Fiscal Position Remark:</strong>
        <span t-field="doc.fiscal_position_id.sudo().note">No further requirements for this payment</span>
    </p>
</div>
```

> **Nota importante**: el `xpath` debe apuntar al elemento `p`, no al `span` hijo ni a un elemento `t`, porque la condición `t-if` vive en el `p`. El texto de la condición debe coincidir exactamente con `not is_html_empty(doc.payment_term_id.note)`.

---

## Vistas modificadas

### Template QWeb `sale.report_saleorder_document` — informes de presupuesto y pedido de venta

**Archivo:** `reports/report_saleorder_document.xml`  
**ID template:** `klo_report_saleorder_document_no_payment_term`  
**Hereda:** `sale.report_saleorder_document`

#### XPath aplicado

```xml
<xpath expr='//p[@t-if="not is_html_empty(doc.payment_term_id.note)"]' position="attributes">
    <attribute name="t-if">False</attribute>
</xpath>
```

**Motivo del cambio:** ocultar la nota de las condiciones de pago en los informes Presupuesto y Pedido. Se desactiva el `t-if` en lugar de utilizar `position="replace"` porque es la técnica menos invasiva: conserva intactos el resto del párrafo y los bloques vecinos, y permite revertir el comportamiento fácilmente. El selector está limitado a la condición exacta de `payment_term_id.note`, por lo que no afecta a `doc.note` ni a `fiscal_position_remark`.

---

## Estructura de archivos

```
klo_report_saleorder_no_payment_term/
├── __init__.py
├── __manifest__.py
├── models/
│   └── __init__.py                    ← Paquete sin modelos ni lógica Python
├── reports/
│   └── report_saleorder_document.xml   ← Herencia del template QWeb del informe
└── static/description/
    ├── icon.png                       ← Icono compartido de KLO
    └── Technical_context.md           ← Este fichero
```

---

## Instalación / Actualización

Comandos ejecutados desde `/opt/odoo18_desarrollo/odoo`:

```bash
# Instalar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d pgrinan_dev -i klo_report_saleorder_no_payment_term --stop-after-init

# Actualizar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d pgrinan_dev -u klo_report_saleorder_no_payment_term --stop-after-init
```

> La base activa documentada es `pgrinan_dev`, según `db_name` en `config/odoo.conf`. Antes de ejecutar estos comandos en otro entorno se debe volver a leer ese parámetro y utilizar su valor. El nombre de la base de datos no está hardcodeado en el código Python ni en el XML del módulo.

---

## Comportamiento esperado

| Situación | Resultado |
|---|---|
| Imprimir un presupuesto con nota en el plazo de pago | La nota de las condiciones de pago NO aparece en el informe |
| Imprimir un pedido de venta con nota en el plazo de pago | La nota de las condiciones de pago NO aparece en el informe |
| El pedido tiene una nota propia (`doc.note`) | La nota del pedido se sigue imprimiendo sin cambios |
| El pedido tiene una observación de posición fiscal | El bloque `fiscal_position_remark` se sigue imprimiendo según su condición original |
| El plazo de pago no tiene nota o no hay plazo asignado | No se renderiza el párrafo de condiciones de pago; no se añade contenido |
| Consultar o utilizar el plazo de pago fuera del informe | El campo y su funcionalidad estándar permanecen intactos |

---

## Posibles adaptaciones futuras

- **Mostrar la nota solo en determinados estados:** en lugar de `False` fijo, el `t-if` podría combinar la comprobación original con `doc.state` para diferenciar presupuestos y pedidos confirmados.
- **Aplicar una condición por empresa o cliente:** la expresión heredada podría incorporar criterios adicionales si solo determinados documentos deben ocultar las condiciones de pago.
- **Ocultar otros bloques del pie:** el mismo patrón de `xpath` + `attribute t-if=False` puede aplicarse con selectores específicos, cuidando no modificar `doc.note` ni `fiscal_position_remark` de forma involuntaria.
- **Hacerlo configurable:** añadir un parámetro de sistema (`ir.config_parameter`) que permita activar o desactivar la visibilidad de la nota sin cambiar el código.
