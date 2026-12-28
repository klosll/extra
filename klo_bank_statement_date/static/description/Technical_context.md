# Technical_context.md — klo_bank_statement_date

## Módulo

| Campo | Valor |
|-------|-------|
| Nombre técnico | `klo_bank_statement_date` |
| Versión | 16.0.1.0.0 |
| Autor | KLO Ingenieria Informatica S.L.L. |
| Licencia | AGPL-3 |
| Ruta | `extra-addons/klo/extra/klo_bank_statement_date/` |

## Descripción

Este módulo restaura, de forma **global para todos los diarios**, el comportamiento de
Odoo 15 para la **fecha de cabecera** de los extractos bancarios
(`account.bank.statement`).

### Problema original

En Odoo 16 el modelo `account.bank.statement` (núcleo
`odoo/addons/account/models/account_bank_statement.py`) cambió respecto a v15:

1. El orden del modelo pasó de `date desc, id desc` a `first_line_index desc`.
   `first_line_index` deriva del `internal_index` de la **primera línea** del extracto,
   que a su vez se construye a partir de la **fecha valor** de la línea.
2. El campo `date` pasó de editable a calculado (`compute='_compute_date_index'`,
   `store=True`) y de **solo lectura**.
3. La validación de saldos `is_valid` (el "rojo" de la vista lista) pasó a encadenar los
   extractos por `first_line_index` en lugar de por `date`.

Esto rompe los extractos **VISA** (diarios de tipo banco con `n43_date_type=fecha_valor`,
p. ej. "Tarjeta VISA 0107 general" y "Tarjeta VISA 1052 contabo"), porque los cargos del
"Visa X" tienen su primera línea en el mes anterior. Al ordenar y encadenar por fecha de
línea, los extractos se intercalan mal y se marcan inválidos (balance inicial distinto al
balance final del extracto anterior).

### Solución

- Se recupera el orden `date desc, id desc` para el modelo.
- Se hace editable el campo `date` (se mantiene su cálculo automático desde las líneas,
  pero solo si no se ha fijado manualmente).
- Se recablea la validación de saldos (`is_valid`) para que compare cada extracto con el
  anterior **por fecha de cabecera**, tanto en el cálculo ORM (`_get_statement_validity`)
  como en la consulta SQL (`_get_invalid_statement_ids`).

Los valores de `balance_start` ya son correctos por fecha de cabecera y **no se tocan**.

> Nota: para diarios de banco/efectivo normales el cambio es neutro, porque ya van en
> orden cronológico.

## Campo(s) añadido(s)/modificado(s)

No se añaden campos nuevos. Se modifica la definición del campo existente `date`:

| Campo | Tipo | String | Cambio |
|-------|------|--------|--------|
| `date` | `Date` | Fecha (cabecera) | Se añade `readonly=False` para que vuelva a ser editable, manteniendo `compute='_compute_date_index'`, `store=True` e `index=True`. |

## Dependencias

- Odoo core: `account`

## Lógica

### Métodos override y por qué

| Modelo | Método | Cambio |
|--------|--------|--------|
| `account.bank.statement` | `_order` (atributo) | `"first_line_index desc"` → `"date desc, id desc"` para ordenar por fecha de cabecera. |
| `account.bank.statement` | `_compute_date_index()` | Igual que el núcleo, pero con la guarda `if not stmt.date:` para **no** sobreescribir la fecha una vez fijada manualmente. |
| `account.bank.statement` | `_compute_is_valid()` | Misma lógica que el núcleo, pero amplía `@api.depends` con `date`, `journal_id` y `balance_start` para que `is_valid` se recalcule al cambiar la fecha o el diario. |
| `account.bank.statement` | `_get_statement_validity()` | Busca el extracto anterior por `date`/`id` (en lugar de `first_line_index`) y compara `balance_start` con su `balance_end_real`. Devuelve `True` si no hay `date`. |
| `account.bank.statement` | `_get_invalid_statement_ids()` | Misma consulta SQL del núcleo, cambiando el `ORDER BY` de la ventana `LAG(...) OVER (PARTITION BY journal_id ...)` de `first_line_index` a `date, id`. |

### Detalle de `_get_statement_validity`

- Si `date` es falsa → se considera válido (caso borde de extracto nuevo sin fecha).
- Busca el extracto previo del mismo `journal_id` con `date` menor, o igual `date` pero
  `id` menor.
- Devuelve `True` si no hay previo, o si `balance_start` coincide (según decimales de la
  moneda) con `balance_end_real` del previo.

### Detalle de `_get_invalid_statement_ids`

Se conserva la estructura SQL del núcleo (JOINs a `res_company`, `account_journal`,
`res_currency` para obtener `decimal_places` y la moneda del diario), pero:

- `WHERE st.first_line_index IS NOT NULL` → `WHERE st.date IS NOT NULL`.
- `ORDER BY st.first_line_index` → `ORDER BY st.date, st.id`.
- Se fuerza `flush_model` de `date` (y se elimina el de `first_line_index`).

## Vistas modificadas

**No se modifican vistas.** El campo `date` ya se muestra en la vista de formulario
(`account_statement_base` / `account_reconcile_oca`) y, al hacerlo editable desde el
modelo (`readonly=False`), se vuelve editable en la vista sin necesidad de XPath.

## Estructura de archivos

```
klo_bank_statement_date/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── account_bank_statement.py
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

## Instalación / Actualización

```bash
# Instalar el módulo
python odoo-bin -c /opt/odoo16_desarrollo/config/odoo.conf -d klo -i klo_bank_statement_date --stop-after-init

# Actualizar el módulo
python odoo-bin -c /opt/odoo16_desarrollo/config/odoo.conf -d klo -u klo_bank_statement_date --stop-after-init
```

## Posibles adaptaciones futuras

- Si en el futuro se necesitase limitar el cambio a un subconjunto de diarios (p. ej. solo
  los de tarjeta VISA con `n43_date_type=fecha_valor`), se podría condicionar el orden y
  la validación a un grupo de diarios mediante contexto o un campo de configuración, en
  lugar de aplicar el cambio global.
- Si se detectan extractos históricos con `date` vacía (anteriormente calculada desde
  líneas), revisar que `_compute_date_index` los rellene en el primer recálculo tras
  actualizar el módulo.
- Si apareciera un conflicto con otro módulo que también sobrescriba
  `_get_invalid_statement_ids` o `_order`, revisar el orden de carga en `addons_path`
  (los módulos de `extra-addons/klo/extra` cargan antes que OCA).
