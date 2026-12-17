# Módulo

| Campo | Valor |
|---|---|
| Nombre técnico | klo_tasks |
| Nombre | KLO - Ajustes en Proyectos y Tareas |
| Versión | 18.0.1.2.0 |
| Autor | KLO Ingeniería Informática S.L.L. |
| Licencia | AGPL-3 |
| Ruta | extra-addons/klo/extra/klo_tasks/ |

# Descripción

Ajustes sobre tareas (project.task) de Odoo 18:
1. Muestra siempre el cliente en la vista Kanban de tareas (no solo en proyectos facturables).
2. Permite seleccionar el cliente antes que el proyecto (y sin proyecto) en el formulario de tarea, tanto al crear desde Kanban como desde Lista. Reordena Cliente antes de Proyecto.
3. Al seleccionar el proyecto, filtra para mostrar solo proyectos no finalizados y, si hay cliente, solo los proyectos de ese cliente.
4. Elimina el agrupamiento por defecto por Etapa (stage_id) en las vistas Kanban y Lista de tareas de proyecto; el usuario puede agrupar manualmente cuando lo necesite (R4).
5. En las tareas de un proyecto, la vista Lista es la vista por defecto (intercambia la secuencia de las vistas Kanban y Lista de la acción act_project_project_2_project_task_all) y permite reordenar las tareas arrastrando el asa del campo Secuencia (widget="handle" en sequence + default_order que empieza por sequence) (R5).
6. En proyectos (project.project) y tareas (project.task) de uso interno, el contacto/cliente (partner_id) no se suscribe automáticamente como seguidor (message_follower_ids) ni se sugiere como destinatario en el chatter; se mantiene como dato (facturación/referencia) y puede añadirse manualmente si se necesita (R6).

# Campo(s) añadido(s)

Ninguno. El módulo no añade campos; sobrescribe lógica y vistas.

# Dependencias

- project
- sale_project (campo allow_billable que oculta el cliente)
- project_status (OCA): campo project.project.project_status y project.status.is_closed para determinar "proyecto finalizado".

# Lógica

- Sobrescribe `_compute_partner_id` de project.task: solo autocompleta el cliente desde el proyecto o la tarea padre cuando está vacío; nunca lo borra. Esto reemplaza (sin super) el método de project (que borraba el cliente sin proyecto) y el de sale_project (que borraba el cliente en tareas no facturables).
- Redefine `privacy_visibility` en project.project con `default='employees'` (el core usa `default='portal'`): al crear un proyecto interno no se dispara `_change_privacy_visibility('portal')`, de modo que partner_id no se suscribe al proyecto ni se propaga a sus tareas. Se conservan el resto de atributos del campo original (selection, string, required, help, tracking).
- Sobrescribe `_message_get_suggested_recipients` en project.task: filtra al cliente (partner_id) de la lista de destinatarios sugeridos para que no se suscriba ni reciba notificaciones. Conserva íntegra la sugerencia del asignado (user_id) y la auto-suscripción de los asignados (user_ids).

# Vistas modificadas

- project.view_task_kanban: fuerza invisible=0 en partner_id de la tarjeta (R1).
- project.view_task_form2: mueve partner_id (clase o_task_customer_field) antes del proyecto, fuerza invisible=0, y cambia el dominio de project_id (R2 y R3).
- project.quick_create_task_form: añade partner_id antes de project_id y cambia el dominio de project_id (R2 y R3).
- project.view_task_kanban: elimina el atributo default_group_by del elemento <kanban>, que en el core vale stage_id (R4).
- project.view_task_tree2: elimina el atributo default_group_by del elemento <list>, fijado a stage_id por esa vista (R4).
- project.act_project_project_2_project_task_all (ir.actions.act_window.view): intercambia la secuencia de sus vistas Kanban (project.project_task_kanban_action_view pasa de 10 a 20) y Lista (project.project_task_tree_action_view pasa de 20 a 10), de modo que la Lista es la vista por defecto en las tareas de un proyecto (R5). No afecta a la acción action_view_task del menú global "Tareas".
- project.view_task_tree2: convierte sequence en widget="handle" (asa de arrastre), la hace visible (column_invisible="0"), elimina su atributo readonly y fija default_order="sequence, priority desc, state, date_deadline asc, id desc" en el elemento <list> para habilitar el arrastre (R5).

Dominio de project_id (formulario completo):
['&', '&', '&', '|', ('company_id','=',False), ('company_id','=?',company_id), ('active','=',True), ('partner_id','=?',partner_id), '|', ('project_status','=',False), ('project_status.is_closed','=',False)]

Dominio de project_id (formulario rápido): igual pero conservando el filtro type_ids por default_stage_id.

# Estructura de archivos

klo_tasks/
├── __init__.py
├── __manifest__.py
├── models/
│   ├── __init__.py
│   ├── project_project.py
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
- Las vistas "Mis tareas" (personal_stage_type_id) y "Todas las tareas" (project_id) conservan su agrupación por diseño: sus vistas primarias se aplican después de las extensiones de su vista padre. Para quitar ahí también el agrupamiento habría que heredar directamente esas vistas primarias.
- La vista Lista project.view_task_tree2 es compartida: el orden por secuencia (default_order) y el asa de arrastre del campo Secuencia también afectan a "Todas las tareas" (sin agrupar) y al menú global "Tareas". "Mis tareas" (agrupada por etapa personal) no muestra el asa.
- Si un proyecto se pone manualmente en visibilidad 'portal', `_change_privacy_visibility('portal')` se ejecuta con normalidad y el cliente sí se suscribirá; es un comportamiento intencional (no se sobrescribe `_change_privacy_visibility`).
