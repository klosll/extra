# Technical Context — `klo_timesheet_tasks`

## Módulo
| Campo | Valor |
|---|---|
| **Nombre técnico** | `klo_timesheet_tasks` |
| **Versión** | 18.0.1.0.0 |
| **Autor** | KLO Ingeniería Informática S.L.L. |
| **Licencia** | AGPL-3 |
| **Ubicación** | `/opt/odoo18_desarrollo/odoo/extra-addons/klo/extra/klo_timesheet_tasks/` |

---

## Descripción

Al crear una tarea (`project.task`) desde una línea del parte de horas (`account.analytic.line`),
el campo **"Asignados"** (`user_ids`) quedaba vacío. Esto ocurría porque el quick-create de tarea
usa el widget `task_with_hours` del campo `task_id` en las vistas de `hr_timesheet`, y el contexto
de ese campo lleva `default_project_id`. En `project.task.default_get`, al estar presente
`project_id`, no se ejecuta la rama que asigna el usuario actual, dejando `user_ids` vacío.

Este módulo resuelve el problema **solo con vistas** (sin Python): pre-rellena `user_ids` vía
contexto con la clave `default_user_ids` usando el patrón idiomático del core de Odoo:
`'default_user_ids': [(4, uid)]`. Así, el usuario activo queda asignado automáticamente a la tarea.

Además, en la vista **LISTA** (`hr_timesheet_line_tree`), el campo **"Tarea"** (`task_id`) es ahora
navegable: muestra la flechita/enlace para abrir el formulario de la tarea. Esto se consigue
sobrescribiendo el atributo `options` del campo con `{'no_create_edit': True, 'no_open': False}`; la
clave que habilita la navegación es `no_open: False`.

---

## Dependencias

| Módulo | Propósito |
|---|---|
| `hr_timesheet` | Provee las vistas `hr_timesheet_line_tree` y `hr_timesheet_line_form` que se heredan |

---

## Lógica

No hay lógica Python. La pre-asignación de `user_ids` se consigue inyectando en el contexto del campo
`task_id` la clave `default_user_ids` con el valor `[(4, uid)]`; la navegabilidad del campo Tarea en
la vista LISTA se consigue aparte mediante el atributo `options` (ver más abajo).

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
`task_id` para habilitar la navegación, mientras que el contexto con `default_user_ids` sigue igual en
ambas vistas.

---

## Vistas modificadas

| Vista base heredada | Modelo | Cambio |
|---|---|---|
| `hr_timesheet.hr_timesheet_line_tree` | `account.analytic.line` | Añade `default_user_ids`: `[(4, uid)]` al `context` del campo `task_id` (reemplazando el contexto completo, conservando las claves existentes). Además añade el atributo `options` con `no_open: False` (`{'no_create_edit': True, 'no_open': False}`) para que la tarea sea navegable desde la lista |
| `hr_timesheet.hr_timesheet_line_form` | `account.analytic.line` | Añade `default_user_ids`: `[(4, uid)]` al `context` del campo `task_id` (solo contexto; sin cambio de `options`) |

En ambas vistas (LIST y FORM):

```xml
<xpath expr="//field[@name='task_id']" position="attributes">
    <attribute name="context">{...}</attribute>
</xpath>
```

Solo en la vista LIST, además:

```xml
<xpath expr="//field[@name='task_id']" position="attributes">
    <attribute name="context">{...}</attribute>
    <attribute name="options">{'no_create_edit': True, 'no_open': False}</attribute>
</xpath>
```

---

## Estructura de archivos

```
klo_timesheet_tasks/
├── __init__.py
├── __manifest__.py
├── models/
│   └── __init__.py                 ← Solo cabecera de licencia (sin imports todavía)
├── views/
│   └── hr_timesheet_views.xml      ← Dos herencias de vistas de hr_timesheet
└── static/description/
    ├── icon.png
    └── Technical_context.md        ← Este fichero
```

---

## Instalación / Actualización

```bash
# Instalar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d klo_dev18 -i klo_timesheet_tasks --stop-after-init

# Actualizar
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf \
  -d klo_dev18 -u klo_timesheet_tasks --stop-after-init
```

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
