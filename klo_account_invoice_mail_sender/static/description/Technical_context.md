# Technical Context — `klo_account_invoice_mail_sender`

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_account_invoice_mail_sender` |
| **Nombre legible** | KLO - Remitente y destinatarios del correo de factura |
| **Versión** | 18.0.1.2.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Accounting |
| **Ubicación** | `extra-addons/klo/extra/klo_account_invoice_mail_sender/` |
| **Fecha de creación** | 2026-12-03 |
| **Odoo** | 18.0 Community |

---

## Descripción

Adapta el envío de la plantilla estándar de factura de cliente (`account.email_template_edi_invoice`) para que:

1. El usuario que lanza «Enviar e imprimir» sea el remitente, el autor del mensaje y el firmante, tanto en el envío individual síncrono como en el envío masivo ejecutado por el cron.
2. El correo y las notificaciones lleguen únicamente a los partners indicados en `partner_ids` (el cliente y los destinatarios adicionales seleccionados), sin incluir a los seguidores del documento.

En el flujo masivo, Odoo ejecuta el cron con la identidad del planificador. El módulo recupera `author_user_id` de `account.move.sending_data` para renderizar la plantilla con la identidad original. Además, evita que el subtipo `mail.mt_comment`, seguido por defecto, añada seguidores a la lista de notificados.

No se modifica la plantilla de abono (`account.email_template_edi_credit_note`) ni otras plantillas. El comercial de la factura (`object.invoice_user_id`) deja de determinar el remitente y la firma únicamente en la plantilla de factura indicada.

---

## Campo(s) añadido(s)

No se añade ni modifica ningún campo de modelos. El módulo:

- Redefine los valores de los campos existentes `email_from` y `report_template_ids` en el registro `account.email_template_edi_invoice`.
- Lee el campo estándar `account.move.sending_data`, sin alterar su definición.
- Extiende métodos de `account.move.send`, `mail.template` y `mail.thread`.

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `account` | Proporciona las facturas, los asistentes de envío, el cron y la plantilla `account.email_template_edi_invoice` |
| `mail` | Proporciona `mail.template`, `mail.thread`, el cálculo de destinatarios y el contexto QWeb con `user` |

Ambas dependencias son directas y están declaradas en `depends`. No existen dependencias OCA ni dependencias directas con otros módulos KLO.

### Compatibilidad con `klo_invoice_email_transfer_note`

`klo_invoice_email_transfer_note` redefine el `body_html` completo de la misma plantilla y fija su traducción `es_ES`. Este módulo **no redeclara `body_html`, no escribe traducciones y no declara una dependencia** con aquel.

La firma se cambia sobre la cadena fuente ya traducida que llega al render, sustituyendo solamente las expresiones `object.invoice_user_id.signature` por `user.signature`. Por tanto:

- Se conservan el cuerpo y las traducciones gestionados por `klo_invoice_email_transfer_note`.
- Ambos módulos pueden instalarse o actualizarse por separado y en cualquier orden.
- El reemplazo funciona en cualquier idioma mientras se mantenga la expresión técnica QWeb de la firma.
- El XML de este módulo escribe únicamente `email_from` y `report_template_ids`, por lo que no pisa el cuerpo al actualizar.

---

## Lógica

### Remitente y autor

Para el remitente, `data/mail_template_data.xml` define en `account.email_template_edi_invoice`:

```xml
<field name="email_from">{{ user.email_formatted }}</field>
```

El registro se incluye en `<data noupdate="0">` para aplicar el cambio al instalar. Como el xmlid core está marcado como `noupdate`, Odoo ignora su reescritura durante las actualizaciones; el vaciado de informes dinámicos se fuerza aparte mediante una `<function>`. El autor del chatter se deriva de los parámetros estándar del envío; no se sobrescribe directamente `author_id`.

### Firma en tiempo de render

`models/mail_template.py` extiende `mail.template` con dos métodos:

1. **`_render_field`**: para `body_html` de la plantilla de factura, añade la opción temporal `_klo_force_current_user_signature` y la retira al finalizar para no contaminar renders posteriores.
2. **`_render_template`**: detecta el marcador y reemplaza `object.invoice_user_id.signature` por `user.signature` en la cadena recibida antes de delegar en `super()`.

La sustitución solo modifica la cadena en memoria. No altera el `body_html` almacenado ni sus traducciones JSONB.

### Identidad original en el envío asíncrono

`models/account_move_send.py` sobreescribe `_get_mail_default_field_value_from_template`:

1. Lee `author_user_id` de `move.sending_data` cuando está disponible.
2. Rebindea `mail_template` con `self.env(user=author_user_id, su=self.env.su)`. Se conserva expresamente `su`, ya que cambiar de usuario sin ese argumento lo desactivaría.
3. Delega el render en el método del núcleo.

`sending_data` contiene el usuario que abrió el asistente masivo y permanece disponible durante el renderizado del cuerpo y de `email_from`; el núcleo lo limpia al terminar `_generate_and_send_invoices`. En el envío individual no hay ese dato y se mantiene el usuario actual.

### Notificación solo a destinatarios

La misma extensión de `account.move.send` sobreescribe `_send_mail` para añadir el contexto `mail_notify_recipients_only=True` únicamente al movimiento que se está enviando.

`models/mail_thread.py` sobreescribe `_notify_get_recipients`:

1. Obtiene del núcleo los destinatarios calculados por `partner_ids`, subtipo y seguidores.
2. Si encuentra el contexto anterior, conserva solo los IDs incluidos en `msg_vals['partner_ids']` o, cuando no hay `msg_vals`, en `message.partner_ids`.
3. Devuelve la lista filtrada, excluyendo a los seguidores aunque sigan `mail.mt_comment`.

El filtro no afecta a otros `message_post` del chatter ni a otros modelos fuera del envío de factura que activa el contexto.

### Comportamiento esperado

| Situación | Resultado |
|---|---|
| Envío individual de factura | Remitente, autor y firma del usuario actual; solo reciben notificación los destinatarios explícitos |
| Envío masivo procesado por cron | Se recupera la identidad almacenada en `sending_data`; no se usa OdooBot/root como remitente o firmante |
| Seguidor interno suscrito a «Conversaciones» | No recibe correo ni notificación del envío de factura |
| Destinatario adicional incluido en `mail_partner_ids` | Sí recibe la notificación, aunque no sea seguidor |
| Abono u otra plantilla | Sin cambios de remitente o firma; el filtro se limita al `_send_mail` de `account.move.send` |

---

## Corrección adjuntos duplicados (18.0.1.2.0)

Al enviar una factura, el correo incluía dos PDF: `account.move.send` adjunta siempre el PDF principal (`invoice_pdf_report_file`) y los informes adicionales de `report_template_ids` en `account.email_template_edi_invoice` se renderizan como adjuntos dinámicos. El informe `klo_klo.klo_report_invoice_without_notes` configurado en esa plantilla generaba así un segundo PDF duplicado.

El campo del registro elimina los informes adicionales únicamente en instalaciones nuevas:

```xml
<field name="report_template_ids" eval="[(5, 0, 0)]"/>
```

El xmlid core `account.email_template_edi_invoice` está marcado como `noupdate` en `ir_model_data`. Por ello, `_load_records` ignora la reescritura del registro durante `-u`, aunque el archivo del módulo use `<data noupdate="0">`. Para garantizar el vaciado en bases de datos existentes, el XML ejecuta al final:

```xml
<function model="mail.template" name="_klo_clear_invoice_dynamic_reports" eval="[ref('account.email_template_edi_invoice')]"/>
```

Las etiquetas `<function>` sí se ejecutan en cada actualización. Esta invoca `_klo_clear_invoice_dynamic_reports`, que vacía `report_template_ids`; por tanto, el campo protege las instalaciones nuevas y la función garantiza el vaciado en cada `-u klo_account_invoice_mail_sender`. La plantilla de factura no debe alojar informes dinámicos mientras este módulo esté instalado.

El envío conserva únicamente el PDF principal, sin modificar el informe KLO ni su impresión. Para elegir otro informe como PDF principal del correo debe configurarse `invoice_template_pdf_report_id` en el cliente/empresa o seleccionarse en el asistente de envío; no debe añadirse a `report_template_ids` de la plantilla.

---

## Vistas modificadas

Ninguna. No se heredan vistas, plantillas QWeb de interfaz ni informes. El registro `mail.template` de datos no es una vista.

---

## Estructura de archivos

```
klo_account_invoice_mail_sender/
├── __init__.py
├── __manifest__.py
├── data/
│   └── mail_template_data.xml       ← Define el remitente y evita adjuntos dinámicos duplicados
├── models/
│   ├── __init__.py
│   ├── account_move_send.py         ← Identidad en cron y contexto de destinatarios
│   ├── mail_template.py             ← Ajusta la firma durante el render
│   └── mail_thread.py               ← Excluye seguidores de las notificaciones
├── tests/
│   ├── __init__.py
│   └── test_account_move_send.py    ← Envíos individual y masivo
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

La base de datos debe leerse de `db_name` en `config/odoo.conf`; no está fijada en el módulo. Desde el directorio `odoo/` del proyecto:

```bash
# Instalar
python odoo-bin -c ../config/odoo.conf \
  -d <nombre_base_datos> \
  -i klo_account_invoice_mail_sender --stop-after-init

# Actualizar
python odoo-bin -c ../config/odoo.conf \
  -d <nombre_base_datos> \
  -u klo_account_invoice_mail_sender --stop-after-init

# Ejecutar las pruebas del módulo
python odoo-bin -c ../config/odoo.conf \
  -d <nombre_base_datos> --test-enable \
  -u klo_account_invoice_mail_sender --stop-after-init
```

Comprobaciones funcionales recomendadas:

- Enviar una factura con un seguidor interno suscrito a `mail.mt_comment`: solo el cliente y los destinatarios adicionales deben figurar en `mail.notification`.
- Repetir con varias facturas y ejecutar el cron con una identidad distinta: el remitente, el autor y la firma deben corresponder al usuario que lanzó el asistente.
- Verificar que el abono conserva su comportamiento estándar.
- Con `klo_invoice_email_transfer_note` instalado, comprobar que las instrucciones de transferencia y su traducción siguen intactas.

---

## Posibles adaptaciones futuras

- Añadir un fallback de correo para usuarios sin dirección configurada, valorando el impacto en el autor derivado.
- Extender el remitente o la firma a otras plantillas solo mediante una lista explícita de IDs externos.
- Revisar las constantes de sustitución si una personalización cambia las expresiones QWeb de la firma.
- Revisar las tres sobreescrituras ante cambios en `account.move.send`, `_notify_get_recipients` o las opciones de `mail.render.mixin` en futuras versiones.
- Añadir pruebas de render para inglés y español y de aislamiento respecto a la plantilla de abono.

---

## Historial de cambios

| Versión | Fecha | Descripción |
|---|---|---|
| 18.0.1.0.0 | 2026-12-03 | Remitente y firma del usuario actual |
| 18.0.1.0.0 | 2026-12-10 | Identidad original en el cron, notificaciones solo a destinatarios y pruebas de ambos flujos |
| 18.0.1.1.0 | 2026-12-23 | Eliminación de los informes dinámicos que duplicaban el PDF del correo de factura |
| 18.0.1.2.0 | 2026-12-23 | Vaciado de informes dinámicos en actualizaciones mediante una función de datos y test de regresión |

---

## Sobre KLO

**KLO Ingeniería Informática S.L.L.**  
Especialistas en personalización e implantación de Odoo ERP.  
[www.klo.es](https://www.klo.es)
