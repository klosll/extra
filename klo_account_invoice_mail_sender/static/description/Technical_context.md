# Technical Context — `klo_account_invoice_mail_sender`

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_account_invoice_mail_sender` |
| **Nombre legible** | KLO - Remitente de factura = usuario logueado |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Accounting |
| **Ubicación** | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_account_invoice_mail_sender/` |
| **Fecha de creación** | 2026-12-03 |
| **Odoo** | 18.0 Community |

---

## Descripción

Adapta exclusivamente la plantilla estándar de correo de factura de cliente (`account.email_template_edi_invoice`) para que el usuario que ejecuta el envío sea:

1. El remitente del correo, mediante `user.email_formatted` en `email_from`.
2. El autor del mensaje en el chatter, de forma derivada del remitente.
3. El firmante del cuerpo, mediante `user.signature` durante el render.

No se modifica la plantilla de abono (`account.email_template_edi_credit_note`) ni ninguna otra plantilla. El comercial de la factura (`object.invoice_user_id`) deja de determinar el remitente y la firma únicamente en este envío.

---

## Campo(s) añadido(s)

No se añade ni modifica ningún campo de modelos. El módulo solo redefine el valor del campo existente `email_from` en el registro de datos `account.email_template_edi_invoice` y extiende métodos de render de `mail.template`.

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `account` | Proporciona las facturas y la plantilla `account.email_template_edi_invoice` |
| `mail` (transitiva) | Proporciona `mail.template`, `mail.render.mixin` y el contexto QWeb con `user` |

No existen dependencias OCA ni dependencias directas con otros módulos KLO.

### Compatibilidad con `klo_invoice_email_transfer_note`

`klo_invoice_email_transfer_note` redefine el `body_html` completo de la misma plantilla y fija su traducción `es_ES`. Este módulo **no redeclara `body_html`, no escribe traducciones y no declara una dependencia** con aquel.

La firma se cambia sobre la cadena fuente ya traducida que llega al render, sustituyendo solamente las expresiones `object.invoice_user_id.signature` por `user.signature`. Por tanto:

- Se conservan el cuerpo y las traducciones gestionados por `klo_invoice_email_transfer_note`.
- Ambos módulos pueden instalarse o actualizarse por separado y en cualquier orden.
- El reemplazo funciona en cualquier idioma mientras la expresión técnica QWeb de la firma se mantenga, incluido `es_ES`.
- El XML de este módulo escribe únicamente `email_from`, por lo que no pisa el contenido del cuerpo al actualizar.

---

## Lógica

### Remitente y autor

`data/mail_template_data.xml` actualiza únicamente `account.email_template_edi_invoice` con:

```xml
<field name="email_from">{{ user.email_formatted }}</field>
```

El registro se incluye en `<data noupdate="0">` para aplicar el cambio tanto al instalar como al actualizar el módulo en bases existentes. El autor del chatter se deriva del remitente por el flujo estándar de correo; no se sobrescribe `author_id` ni la lógica del chatter.

### Firma en tiempo de render

`models/mail_template.py` extiende `mail.template` con dos métodos:

1. **`_render_field`**: cuando el campo es `body_html` y `self.id` coincide con el ID externo `account.email_template_edi_invoice`, añade la opción temporal `_klo_force_current_user_signature`. No se activa para otros campos ni para otras plantillas. Al finalizar, retira el marcador de las opciones del campo porque el núcleo actualiza ese diccionario y no debe conservarlo para renders posteriores.
2. **`_render_template`**: conserva `@api.model`, detecta el marcador y reemplaza todas las apariciones de `object.invoice_user_id.signature` por `user.signature` en la cadena recibida. La sustitución alcanza tanto la condición `is_html_empty` como el `t-out` de la firma. Después delega en `super()`.

El marcador se elimina de la copia de `options` antes de llamar al núcleo porque `_render_template` solo admite las opciones estándar `post_process` y `preserve_comments`.

El `template_src` ya está traducido cuando llega a `_render_template`; por ello no se consulta ni se escribe el JSONB de traducciones. El reemplazo afecta solo a la cadena en memoria de ese render, es idempotente y no altera el `body_html` almacenado.

### Alcance

| Situación | Resultado |
|---|---|
| Envío con `account.email_template_edi_invoice` | Remitente y firma del usuario actual; autor derivado del remitente |
| Render de `account.email_template_edi_credit_note` | Sin cambios |
| Render de cualquier otra plantilla | Sin cambios |
| Cuerpo personalizado por `klo_invoice_email_transfer_note` | Se conserva; solo cambia la expresión de firma en memoria |

---

## Vistas modificadas

Ninguna. No se heredan vistas, plantillas QWeb de interfaz ni informes. El registro `mail.template` de datos no es una vista.

---

## Estructura de archivos

```
klo_account_invoice_mail_sender/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── mail_template.py          ← Ajusta la firma durante el render
├── data/
│   └── mail_template_data.xml    ← Redefine únicamente email_from
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

Comandos para la base de datos `klo_dev18`:

```bash
# Instalar
python /opt/odoo18_desarrollo/odoo/odoo-bin \
  -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d klo_dev18 \
  -i klo_account_invoice_mail_sender --stop-after-init

# Actualizar
python /opt/odoo18_desarrollo/odoo/odoo-bin \
  -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d klo_dev18 \
  -u klo_account_invoice_mail_sender --stop-after-init
```

Tras la instalación o actualización, comprobar con dos usuarios que tengan correo y firma diferentes:

- El remitente y el autor corresponden al usuario que envía, no al comercial/creador de la factura.
- El cuerpo contiene la firma del usuario que envía y omite el bloque si su firma está vacía.
- Una factura enviada después de un abono, y viceversa, no contamina el comportamiento de la otra plantilla.
- El abono conserva su remitente y su firma estándar.
- Con `klo_invoice_email_transfer_note` instalado, las instrucciones de transferencia y su traducción española siguen intactas.

---

## Posibles adaptaciones futuras

- Añadir un fallback de correo si se requiere cubrir usuarios sin dirección configurada, valorando expresamente el impacto en el autor derivado.
- Extender el mismo comportamiento a otras plantillas solo mediante una lista explícita de IDs externos; no ampliar el reemplazo globalmente.
- Revisar las constantes de búsqueda/reemplazo si una personalización futura cambia las expresiones QWeb de la firma.
- Revisar los overrides ante cambios en las firmas o en la validación de opciones de `mail.render.mixin` en futuras versiones de Odoo.
- Añadir pruebas unitarias de render para inglés y español, convivencia con `klo_invoice_email_transfer_note` y aislamiento respecto a la plantilla de abono.
