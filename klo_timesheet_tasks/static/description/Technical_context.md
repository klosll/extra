# Technical Context — `klo_timesheet_tasks`

## Módulo
| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_timesheet_tasks` |
| **Versión** | 18.0.1.1.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Ubicación** | `/opt/odoo18_desarrollo/extra-addons/klo/extra/klo_timesheet_tasks/` |

---

## Descripción

Al crear una tarea (`project.task`) desde una línea del parte de horas (`account.analytic.line`),
el campo **"Asignados"** (`user_ids`) quedaba vacío. Esto ocurría porque el quick-create de tarea
usa el widget `task_with_hours` del campo `task_id` en las vistas de `hr_timesheet`, y el contexto
de ese campo lleva `default_project_id`. En `project.task.default_get`, al estar presente
`project_id`, no se ejecuta la rama que asigna el usuario actual, dejando `user_ids` vacío.

Este módulo resuelve ese problema vía contexto: pre-rellena `user_ids` con la clave
`default_user_ids` usando el patrón idiomático del core de Odoo: `'default_user_ids': [(4, uid)]`.
Así, el usuario activo queda asignado automáticamente a la tarea. Además, en la vista **LISTA**
el campo **"Tarea"** (`task_id`) es navegable (enlace para abrir el formulario de la tarea).

Además, este módulo modifica el comportamiento del botón **"Cerrar tarea"** (icono de carpeta) que
el módulo OCA `hr_timesheet_task_stage` añade a la lista de líneas del parte de horas. Antes ese
botón movía la tarea a una **etapa plegada** (`fold=True`); ahora, en su lugar, cambia el
**estado** de la tarea a **"Hecho"** (`state = '1_done'`), sin tocar la etapa. El botón
complementario **"Abrir tarea"** (icono de carpeta abierta) devuelve el estado a
**"En curso"** (`state = '01_in_progress'`).

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `hr_timesheet` | Provee las vistas `hr_timesheet_line_tree` y `hr_timesheet_line_form` que se heredan |
| `hr_timesheet_task_stage` | Módulo OCA (`/opt/odoo18_desarrollo/extra-addons/oca/timesheet/hr_timesheet_task_stage/`) que añade los botones "Cerrar/Abrir tarea" y los métodos `action_close_task`, `action_open_task` y `action_toggle_task_stage`. Se sobreescriben sus métodos y se redefine el campo `is_task_closed`. |

---

## Lógica

### Pre-asignación de `user_ids` (solo vistas, sin Python)

- `(4, uid)` es un comando Many2many que **añade** (`4`) el registro `uid` (usuario activo) al
  conjunto sin eliminar el resto.
- `uid` se evalúa al usuario de la sesión activa en el momento del quick-create.
- Al llegar a `project.task.default_get`, `user_ids` ya trae el usuario, por lo que la rama de
  asignación del usuario actual ya no es necesaria.

El contexto resultante del campo `task_id` queda exactamente así en ambas vistas:

```
{'default_project_id': project_id, 'search_default_my_tasks': True, 'search_default_open_tasks': True, 'default_user_ids': [(4, uid)]}
```

En la vista **LISTA** se añade además `options="{'no_create_edit': True, 'no_open': False}"` al campo
`task_id` para habilitar la navegación.

### Cierre/apertura de tarea por estado (Python)

Se hereda `account.analytic.line` para sobreescribir el comportamiento del módulo OCA
`hr_timesheet_task_stage`:

```python
class AccountAnalyticLine(models.Model):
    _inherit = "account.analytic.line"

    # Redefinimos el related del módulo OCA para que la visibilidad de los
    # botones siga el ESTADO de la tarea y no su etapa.
    is_task_closed = fields.Boolean(related="task_id.is_closed", string="Tarea cerrada")

    def action_open_task(self):
        """Reabre la tarea: su estado pasa a 'En curso'."""
        for line in self.filtered("task_id"):
            line.task_id.write({"state": "01_in_progress"})

    def action_close_task(self):
        """Cierra la tarea: su estado pasa a 'Hecho' (antes se movía la etapa)."""
        for line in self.filtered("task_id"):
            line.task_id.write({"state": "1_done"})
```

Puntos relevantes:

- **`is_task_closed`** se redefine como `related="task_id.is_closed"`. En Odoo 18,
  `project.task.is_closed` es un campo computado (no almacenado) que es `True` cuando
  `state in CLOSED_STATES` (`1_done` o `1_canceled`). De este modo, tras "cerrar" la tarea el
  botón "Cerrar" se oculta y aparece el botón "Abrir".
- **`action_close_task`** escribe `state = '1_done'` ("Hecho") en la tarea, en lugar de mover la
  etapa. En Odoo 18 `project.task.state` y `project.task.stage_id` son independientes: escribir
  `state` **no** cambia la etapa.
- **`action_open_task`** escribe `state = '01_in_progress'` ("En curso") para reabrir la tarea.
- **`action_toggle_task_stage`** (heredado del OCA) se mantiene sin sobreescribir: delega en
  `is_task_closed` y en los dos métodos anteriores, por lo que ya sigue el nuevo comportamiento.
- Los valores de `project.task.state` en Odoo 18 son:
  - `01_in_progress` = "In Progress" (es: "En curso")
  - `02_changes_requested` = "Changes Requested"
  - `03_approved` = "Approved"
  - `1_done` = "Done" (es: "Hecho")
  - `1_canceled` = "Cancelled"
  - `04_waiting_normal` = "Waiting"

---

## Vistas modificadas

| Vista base heredada | Modelo | Cambio |
|---|---|---|
| `hr_timesheet.hr_timesheet_line_tree` | `account.analytic.line` | Añade `default_user_ids`: `[(4, uid)]` al `context` del campo `task_id` y el atributo `options` con `no_open: False` (`{'no_create_edit': True, 'no_open': False}`) para que la tarea sea navegable desde la lista |
| `hr_timesheet.hr_timesheet_line_form` | `account.analytic.line` | Añade `default_user_ids`: `[(4, uid)]` al `context` del campo `task_id` (solo contexto; sin cambio de `options`) |

Los botones "Cerrar/Abrir tarea" de la lista (y el botón de estado del formulario) los aporta la
vista `hr_timesheet_task_stage.account_analytic_line_tree`, que hereda la misma vista base. Este
módulo no modifica esas vistas; solo cambia la lógica de sus métodos.

---

## Estructura de archivos

```
klo_timesheet_tasks/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── account_analytic_line.py      ← Redefinición de is_task_closed y sobreescritura de action_open_task / action_close_task
├── views/
│   └── hr_timesheet_views.xml        ← Dos herencias de vistas de hr_timesheet
├── tests/
│   ├── __init__.py
│   └── test_klo_timesheet_tasks.py   ← Tests de cierre/apertura/alternancia por estado
└── static/description/
    ├── icon.png
    └── Technical_context.md          ← Este fichero
```

---

## Instalación / Actualización

```bash
# Instalar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <db_name> -i klo_timesheet_tasks --stop-after-init

# Actualizar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <db_name> -u klo_timesheet_tasks --stop-after-init

# Ejecutar tests
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d <db_name> --test-enable -u klo_timesheet_tasks --stop-after-init
```

La base de datos activa se lee siempre de `db_name` en `config/odoo.conf`.

---

## Posibles adaptaciones futuras

- **Asignar un usuario distinto:** Si en el futuro se desea asignar otro usuario (por ejemplo el
  empleado de la línea del parte en lugar del usuario de sesión), sustituir `uid` por la expresión
  o campo correspondiente dentro del comando `(4, ...)`.
- **Extender a otras vistas:** Si aparecen nuevas vistas de `account.analytic.line` con el widget
  `task_with_hours`, replicar la misma herencia añadiendo la clave `default_user_ids`.
- **Mover a Python si se necesitan reglas:** Si el requisito evoluciona (asignar por rol, proyecto
  o equipo), plantear un `default_get` o `onchange` en `project.task` en lugar de depender solo del
  contexto de la vista.
- **Estado al cerrar:** Si en el futuro se quiere cerrar con un estado distinto (por ejemplo
  `1_canceled`), basta con cambiar el valor escrito en `action_close_task`. Tener en cuenta que
  `project.task.is_closed` ya considera `1_canceled` como cerrado, por lo que el botón "Abrir"
  siempre lo devolvería a "En curso".
