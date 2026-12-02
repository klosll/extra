# Technical Context — `klo_invoice_email_transfer_note`

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_invoice_email_transfer_note` |
| **Nombre legible** | KLO - Instrucciones de transferencia en correo de factura |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Accounting |
| **Ubicación** | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_invoice_email_transfer_note/` |
| **Fecha de creación** | 2026-12-02 |
| **Odoo** | 18.0 Community |

---

## Descripción

Condiciona las instrucciones de pago del correo estándar de factura de cliente (`account.email_template_edi_invoice`) al modo de pago de la factura.

El texto «Please remit payment at your earliest convenience» y su traducción española «Realice su pago lo más pronto posible», junto con la referencia y la cuenta bancaria, solo se muestran en facturas pendientes cuyo modo de pago tenga activado el indicador **Es transferencia bancaria**. Las facturas pagadas o en proceso de pago conservan el mensaje «This invoice is already paid».

---

## Campo añadido: `is_bank_transfer`

| Atributo | Valor |
|---|---|
| **Modelo** | `account.payment.mode` |
| **Tipo** | `Boolean` |
| **String** | `Es transferencia bancaria` |
| **Valor por defecto** | `False` |
| **Finalidad** | Identificar expresamente los modos de pago que deben mostrar las instrucciones de transferencia en el correo de factura |

El indicador es necesario porque el método de pago no permite distinguir de forma fiable una transferencia: varios modos, incluidos los de contado, pueden compartir el método `manual`.

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `account_payment_partner` (OCA) | Añade `payment_mode_id` a `account.move` y aporta la dependencia directa del módulo |
| `account_payment_mode` (OCA, transitiva) | Proporciona el modelo `account.payment.mode` y sus vistas |
| `account` (Odoo, transitiva) | Proporciona las facturas y la plantilla `account.email_template_edi_invoice` |

Rutas OCA:
- `/opt/odoo18_desarrollo/extra-addons/oca/bank-payment/account_payment_partner/`
- `/opt/odoo18_desarrollo/extra-addons/oca/bank-payment/account_payment_mode/`

---

## Lógica

### Marcado inicial de modos de pago

El `post_init_hook(env)` se ejecuta al instalar el módulo y activa `is_bank_transfer` en los modos existentes cuyo nombre contenga `transferencia`, sin distinguir mayúsculas:

```python
env["account.payment.mode"].search([("name", "ilike", "%transferencia%")]).write(
    {"is_bank_transfer": True}
)
```

Esto prepara automáticamente modos como «Transferencia cobro» y «Transferencia pago». Los modos creados posteriormente deben marcarse manualmente desde su formulario.

### Condición del correo

En `data/mail_template_data.xml` se redeclara únicamente `body_html` de `account.email_template_edi_invoice`. El bloque de pago pasa de un `t-else` incondicional a:

```xml
<t t-if="object.payment_state in ('paid', 'in_payment')">
    This invoice is already paid.
</t>
<t t-elif="object.payment_mode_id.is_bank_transfer">
    ...
</t>
```

Comportamiento resultante:

| Situación | Resultado |
|---|---|
| Factura pagada o en proceso de pago | Muestra el mensaje de factura pagada |
| Factura pendiente con modo marcado como transferencia | Muestra la solicitud de pago y, si existen, la referencia y la cuenta bancaria |
| Factura pendiente con otro modo de pago o sin modo | No muestra ninguno de los dos bloques de pago |

La plantilla está dentro de `<data noupdate="0">` para que el `body_html` personalizado se vuelva a aplicar al actualizar este módulo, aunque el registro estándar sea originalmente `noupdate="1"`. El resto de campos de `mail.template` no se redeclara.

### Traducción española

`models/mail_template.py` define `_BODY_ES_ES`, una copia del cuerpo español con la misma condición `t-elif`, y el método `_apply_transfer_note_es_translation`. Este método aplica el valor `es_ES` mediante `template.update_field_translations("body_html", {"es_ES": _BODY_ES_ES})`.

La etiqueta `<function model="mail.template" name="_apply_transfer_note_es_translation" />`, situada después del registro en `data/mail_template_data.xml`, ejecuta el método tanto en instalación como en actualización. Es necesario usar la API porque la plantilla estándar es un registro `noupdate` y el importador habitual de traducciones no sobrescribe sus traducciones existentes; `update_field_translations` escribe directamente el valor `es_ES` en el JSONB.

---

## Vistas modificadas

### Formulario de modo de pago

- **Vista heredada:** `account_payment_mode.account_payment_mode_form`
- **Vista nueva:** `klo_invoice_email_transfer_note.account_payment_mode_form_inherit_klo`
- **Cambio:** añade `is_bank_transfer` inmediatamente después de `payment_method_id`.

### Plantilla de correo

- **Registro modificado:** `account.email_template_edi_invoice`
- **Campo modificado:** `body_html`
- **Cambio:** únicamente la condición del bloque de instrucciones de pago; no se usa `xpath` porque `mail.template` no es una vista.

---

## Estructura de archivos

```
klo_invoice_email_transfer_note/
├── __init__.py
├── __manifest__.py
├── hooks.py
├── models/
│   ├── __init__.py
│   ├── account_payment_mode.py
│   └── mail_template.py          ← Aplica la traducción es_ES por API
├── views/
│   └── account_payment_mode_views.xml
├── data/
│   └── mail_template_data.xml    ← Actualiza el body y ejecuta la traducción
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

La base de datos debe ser la configurada en `db_name` dentro de `/opt/odoo18_desarrollo/config/odoo.conf`.

```bash
# Instalar
python /opt/odoo18_desarrollo/odoo/odoo-bin \
  -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <nombre_base_datos> \
  -i klo_invoice_email_transfer_note --stop-after-init

# Actualizar
python /opt/odoo18_desarrollo/odoo/odoo-bin \
  -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <nombre_base_datos> \
  -u klo_invoice_email_transfer_note --stop-after-init
```

En ambos comandos, la carga de datos actualiza primero el `body_html` fuente y después ejecuta la `<function>` que aplica la traducción `es_ES` por API. El `post_init_hook` de marcado por nombre solo se ejecuta durante la instalación; en cambio, `noupdate="0"` permite reaplicar el cuerpo fuente y la traducción al actualizar con `-u`.

Tras instalar o actualizar, comprobar el cuerpo de la plantilla y su traducción española, y enviar facturas de prueba con un modo de transferencia y con otro modo de pago.

---

## Posibles adaptaciones futuras

- Añadir otras lenguas mediante constantes equivalentes y llamadas a `update_field_translations`, manteniendo siempre la misma condición QWeb que en el cuerpo fuente.
- Revisar el override después de actualizaciones de Odoo que modifiquen `account.email_template_edi_invoice`, ya que contiene una copia completa de `body_html`.
- Sustituir el marcado inicial basado en el nombre por una migración específica si se incorporan modos de transferencia con nombres que no contengan `transferencia`.
- Si se necesita preservar personalizaciones manuales del cuerpo del correo o de su traducción española, cambiar la estrategia de actualización: `noupdate="0"` y la `<function>` vuelven a escribir ambos valores en cada actualización del módulo.
