# Módulo

| Campo | Valor |
|---|---|
| Nombre técnico | klo_tasks |
| Nombre | KLO - Ajustes en Proyectos y Tareas |
| Versión | 18.0.1.0.0 |
| Autor | KLO Ingeniería Informática S.L.L. |
| Licencia | AGPL-3 |
| Ruta | extra-addons/klo/extra/klo_tasks/ |

# Descripción

Ajustes sobre tareas (project.task) de Odoo 18:
1. Muestra siempre el cliente en la vista Kanban de tareas (no solo en proyectos facturables).
2. Permite seleccionar el cliente antes que el proyecto (y sin proyecto) en el formulario de tarea, tanto al crear desde Kanban como desde Lista. Reordena Cliente antes de Proyecto.
3. Al seleccionar el proyecto, filtra para mostrar solo proyectos no finalizados y, si hay cliente, solo los proyectos de ese cliente.

# Campo(s) añadido(s)

Ninguno. El módulo no añade campos; sobrescribe lógica y vistas.

# Dependencias

- project
- sale_project (campo allow_billable que oculta el cliente)
- project_status (OCA): campo project.project.project_status y project.status.is_closed para determinar "proyecto finalizado".

# Lógica

- Sobrescribe `_compute_partner_id` de project.task: solo autocompleta el cliente desde el proyecto o la tarea padre cuando está vacío; nunca lo borra. Esto reemplaza (sin super) el método de project (que borraba el cliente sin proyecto) y el de sale_project (que borraba el cliente en tareas no facturables).

# Vistas modificadas

- project.view_task_kanban: fuerza invisible=0 en partner_id de la tarjeta (R1).
- project.view_task_form2: mueve partner_id (clase o_task_customer_field) antes del proyecto, fuerza invisible=0, y cambia el dominio de project_id (R2 y R3).
- project.quick_create_task_form: añade partner_id antes de project_id y cambia el dominio de project_id (R2 y R3).

Dominio de project_id (formulario completo):
['&', '&', '&', '|', ('company_id','=',False), ('company_id','=?',company_id), ('active','=',True), ('partner_id','=?',partner_id), '|', ('project_status','=',False), ('project_status.is_closed','=',False)]

Dominio de project_id (formulario rápido): igual pero conservando el filtro type_ids por default_stage_id.

# Estructura de archivos

klo_tasks/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   └── project_task.py
├── views/
│   └── project_task_views.xml
└── static/description/
    ├── icon.png
    └── Technical_context.md

# Instalación / Actualización

python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf -d klo_dev18 -i klo_tasks --stop-after-init
python odoo-bin -c /opt/odoo18_desarrollo/config/odoo.conf -d klo_dev18 -u klo_tasks --stop-after-init

# Posibles adaptaciones futuras

- Las vistas project.view_task_form_res_partner y project.quick_create_task_form_res_partner (tareas desde la ficha de contacto) no incluyen el filtro de proyecto no finalizado; añadirlo si se desea coherencia.
- Los campos "Sales Order Item" de sale_project quedan en la columna derecha tras mover el cliente; si se desea, reubicarlos junto al cliente.
- Si project_status no estuviera instalado, sustituir el criterio por stage_id.fold.
