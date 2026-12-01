# Technical Context — `klo_sale_invoice_post_own`

## Módulo

| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_sale_invoice_post_own` |
| **Nombre legible** | KLO - Validar facturas de pedidos propios sin Facturación |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Categoría** | Sales/Sales |
| **Dependencias** | `sale` |
| **Ubicación** | `extra-addons/klo/extra/klo_sale_invoice_post_own/` |
| **Fecha creación** | 2026-11-30 |
| **Odoo versión** | 18.0 Community |

---

## Descripción

Permite que un usuario **sin** el grupo `account.group_account_invoice` (Facturación)
pueda **validar/confirmar** (`action_post`) las facturas en borrador que corresponden a
**sus propios pedidos de venta**, sin necesidad de otorgarle permisos de Facturación.

El problema que resuelve es el siguiente: en `account.models.account_move`, el método
`_post()` comienza con la comprobación

```python
if not self.env.su and not self.env.user.has_group('account.group_account_invoice'):
    raise AccessError("You don't have the access rights to post an invoice.")
```

Por tanto, aunque el usuario pueda confirmar el pedido de venta, al pulsar "Confirmar"
sobre la factura en borrador (`account.move.action_post()` → `self._post(soft=False)`)
recibe un `AccessError`.

Este módulo **no** modifica el core, sino que sobrescribe `account.move.action_post()`
para elevar temporalmente a `SUPERUSER_ID` **únicamente** la validación de las facturas
que pertenecen a pedidos propios del usuario, dejando el resto del flujo intacto.

**Importante:** este módulo actúa sobre la **validación de la factura en borrador**, no
sobre la confirmación del pedido de venta.

---

## Campo(s) añadido(s)

Ninguno. El módulo no añade campos, solo hereda métodos y crea un grupo de seguridad.

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `sale` | Aporta el vínculo factura → pedido de venta a través de `account.move.line.sale_line_ids` (campo `sale_line_ids` en `account.move.line`). Cada `sale.order` tiene `user_id` (vendedor) y `create_uid` (creador). Al depender de `sale`, se puede heredar `account.move` sin declarar `account` explícitamente. |

---

## Lógica

### `account.move.action_post()`

Sobrescribe el método estándar de confirmación de la factura:

1. Se calcula `can_bypass`: el usuario debe estar en el grupo
   `klo_sale_invoice_post_own.group_sale_invoice_post_own` **y no** tener
   `account.group_account_invoice`. Si no se cumple, se llama a `super().action_post()`
   (comportamiento estándar, sin elevación).

2. Se separa el conjunto en `own` (facturas propias) y `others` (ajenas) usando
   `_is_own_sale_invoice(user)`.

3. Si no hay facturas propias, se llama a `super().action_post()` estándar.

4. Las facturas **propias** se validan con `own.with_user(SUPERUSER_ID).action_post()`,
   de modo que la comprobación de `account.group_account_invoice` dentro de `_post()`
   queda eludida (porque `self.env.su` es `True` bajo SUPERUSER).

5. Las facturas **ajenas** (`others`) se validan siempre con permisos normales vía
   `super(AccountMove, others).action_post()`, por lo que el usuario recibirá el
   `AccessError` habitual si intenta validar facturas que no le corresponden.

6. Se devuelve `False` (no se devuelve el resultado de las validaciones parciales).

### `_is_own_sale_invoice(user)`

Determina si una factura (registro único, `ensure_one`) es "propia" del usuario. Para
ello recorre `self.line_ids.sale_line_ids.order_id` y devuelve `True` si alguna de las
órdenes de venta vinculadas tiene como vendedor (`user_id`) o como creador (`create_uid`)
al usuario en cuestión.

### Por qué el `sudo` acotado

El `with_user(SUPERUSER_ID)` se aplica **exclusivamente** al subconjunto `own`. Nunca se
hace `self.sudo()` sin filtrar, porque eso permitiría validar facturas ajenas. Las
facturas ajenas se procesan siempre con `super(AccountMove, others)` sin elevación de
privilegios, manteniendo íntegros los controles de acceso estándar de Odoo.

---

## Vistas modificadas

| Vista heredada | Cambio | Motivo |
|---|---|---|
| `account.view_move_form` | Se añade el grupo `klo_sale_invoice_post_own.group_sale_invoice_post_own` al atributo `groups` de los botones `action_post` (`string="Post"` y `string="Confirm"`) mediante `position="attributes"` con `add` y `separator=","`. | El botón estándar lleva `groups="account.group_account_invoice"`, por lo que los usuarios del grupo del módulo (que no tienen Facturación) no lo ven aunque `action_post()` ya les funcione. Al añadir el grupo propio sin quitar el de Facturación, ambos perfiles ven el botón. |

Los usuarios estándar con Facturación (`account.group_account_invoice`) siguen viendo los
botones exactamente igual que antes; el grupo del módulo no se sustituye, se añade.

---

## Estructura de archivos

```
klo_sale_invoice_post_own/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── account_move.py
├── security/
│   └── security.xml
├── views/
│   └── account_move_views.xml
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

```bash
/home/manolo/.local/bin/uv run /opt/odoo18_desarrollo/uv/.venv/bin/python3 \
    /opt/odoo18_desarrollo/odoo/odoo-bin \
    -c /opt/odoo18_desarrollo/config/odoo.conf \
    -d laibanesa_20261129 \
    -u klo_sale_invoice_post_own \
    --stop-after-init
```

---

## Posibles adaptaciones futuras

- Ampliar el criterio de "factura propia" para incluir otros vínculos (por ejemplo,
  facturas de clientes cuyo comercial asignado sea el usuario, aunque el pedido haya
  sido creado por otro).
- Reutilizar el grupo `klo_sale_invoice_post_own.group_sale_invoice_post_own` para
  otros módulos que necesiten el mismo tipo de elevación acotada de privilegios.
- Añadir reglas de registro (`ir.rule`) si en el futuro se quiere restringir la
  visualización de facturas ajenas a los usuarios de este grupo.

---

## Historial de cambios

| Versión | Fecha | Descripción del cambio |
|---|---|---|
| 18.0.1.0.0 | 2026-11-30 | Versión inicial |
| 18.0.1.0.0 | 2026-12-01 | Añadida vista heredada `account.view_move_form` para mostrar los botones "Post"/"Confirmar" a los usuarios del grupo del módulo |

---

## Sobre KLO

**KLO Ingeniería Informática S.L.L.**
Especialistas en personalización e implantación de Odoo ERP.
[www.klo.es](https://www.klo.es)
