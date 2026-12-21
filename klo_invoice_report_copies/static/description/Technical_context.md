# KLO — klo_invoice_report_copies

> Documento técnico del módulo `klo_invoice_report_copies` para Odoo 18.

---

## Identificación del módulo

| Campo            | Valor                                           |
|------------------|-------------------------------------------------|
| Nombre técnico   | `klo_invoice_report_copies`                     |
| Nombre legible   | KLO - Factura: Copias del informe QWeb          |
| Versión          | `18.0.1.0.0`                                    |
| Autor            | KLO Ingeniería Informática S.L.L.               |
| Licencia         | AGPL-3                                          |
| Categoría        | Accounting / Invoicing                          |
| Dependencias     | `account`, `web`                                |
| Ubicación        | `extra-addons/klo/extra/klo_invoice_report_copies` |
| Fecha creación   | 2026-12-21                                      |
| Odoo versión     | 18.0 Community                                  |

---

## Descripción funcional

El módulo permite controlar el número de copias que se imprimen del informe QWeb de factura de venta (cliente) mediante un Parámetro de sistema llamado `invoice_report_copies_number`.

El cálculo del total de copias es: `total_copies = 1 + valor_del_parametro`.

Ejemplos:
- `invoice_report_copies_number = 1` → se imprimen 2 copias totales (original + 1 extra).
- `invoice_report_copies_number = 0` → se imprime 1 copia (solo el original).
- `invoice_report_copies_number = 2` → se imprimen 3 copias totales.

El parámetro solo afecta a facturas de cliente (`account.move` con `move_type = 'out_invoice'`). Para notas de crédito, facturas de proveedor y demás tipos de movimiento, se imprime una sola copia.

Incluye un campo editable en **Ajustes > Facturas de cliente** para modificar el valor sin acceder al menú técnico de Parámetros de sistema.

---

## Campo(s) añadido(s)

| Modelo | Campo | Tipo | String | Comportamiento |
|--------|-------|------|--------|----------------|
| `res.config.settings` | `invoice_report_copies_number` | Integer | Número de copias extra del informe de factura | Almacenado en `ir.config_parameter` con clave `invoice_report_copies_number`. Valor por defecto `0` (solo la copia original). |

---

## Dependencias

- Módulos Odoo: `account`, `web`
- Rutas del proyecto: `extra-addons/klo/extra/klo_invoice_report_copies/`

---

## Lógica

### Parser del informe (`report/report_invoice_parser.py`)

Hereda `report.account.report_invoice` (AbstractModel) y sobrescribe `_get_report_values`:

1. Lee el parámetro `invoice_report_copies_number` de `ir.config_parameter` (sudo). Valor por defecto `0` (solo la copia original).
2. Calcula `total_copies = 1 + max(int(valor), 0)`.
3. Si todos los documentos son `out_invoice`, inyecta en el contexto QWeb:
   - `copies_number`: entero con el total de copias.
   - `copies_range`: lista `[0, 1, ..., total_copies-1]` para iterar en QWeb.
4. Si no son todos `out_invoice`, fuerza `copies_number = 1` y `copies_range = [0]`.

### Plantilla QWeb (`report/report_invoice.xml`)

Hereda `account.report_invoice_document` mediante `inherit_id`:

1. Añade `t-foreach="copies_range or [0]"` y `t-as="copy_idx"` al `<div class="page mb-4">` para repetir el cuerpo del informe N veces.
2. Inserta un `<div style="page-break-after: always;">` después de cada copia excepto la última, condicionado a `o.move_type == 'out_invoice' and copy_idx < copies_number - 1`.

### Configuración (`views/res_config_settings.xml`)

Hereda `account.res_config_settings_view_form` e inserta un `<setting>` con el campo `invoice_report_copies_number` dentro del bloque `invoicing_settings` (Customer Invoices).

### Parámetro de sistema (`data/system_parameters.xml`)

Crea el registro `ir.config_parameter` con clave `invoice_report_copies_number`, valor `1` y `noupdate="1"`.

---

## Vistas modificadas

| Vista | Herencia | Qué se añade |
|-------|----------|--------------|
| `account.res_config_settings_view_form` | `ir.ui.view` con `inherit_id` | Campo `invoice_report_copies_number` dentro del bloque "Customer Invoices" |
| `account.report_invoice_document` | QWeb template con `inherit_id` | `t-foreach` sobre `copies_range` en el div page y page-break entre copias |

---

## Estructura de archivos

```
klo_invoice_report_copies/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── res_config_settings.py       # Herencia res.config.settings con campo
├── report/
│   ├── __init__.py
│   └── report_invoice_parser.py     # AbstractModel: inyecta copies_number / copies_range
│   └── report_invoice.xml           # Herencia QWeb de account.report_invoice_document
├── views/
│   ├── __init__.py
│   └── res_config_settings.xml      # Campo en Ajustes > Facturas de cliente
├── data/
│   └── system_parameters.xml        # ir.config_parameter invoice_report_copies_number
├── security/
│   └── ir.model.access.csv          # Sin ACL adicional (usa ir.config_parameter)
└── static/
    └── description/
        ├── icon.png
        └── Technical_context.md
```

---

## Instalación / Actualización

```bash
# Instalar módulo (usar el db_name definido en config/odoo.conf)
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf -d <db_name> -i klo_invoice_report_copies --stop-after-init

# Actualizar módulo
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf -d <db_name> -u klo_invoice_report_copies --stop-after-init
```

---

## Posibles adaptaciones futuras

- Extender a notas de crédito de cliente (`out_refund`) cambiando la condición `move_type == 'out_invoice'` por `move_type in ('out_invoice', 'out_refund')`.
- Añadir un campo en la vista de formulario de `account.move` para sobrescribir el número de copias por factura individual.
- Añadir grupos de seguridad para restringir quién puede modificar el parámetro desde Ajustes.
