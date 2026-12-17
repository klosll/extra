# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    "name": "KLO - Ajustes en Proyectos y Tareas",
    "version": "18.0.1.2.0",
    "summary": "Cliente siempre visible en Kanban, seleccionable antes del proyecto, filtrado de proyectos no finalizados, sin agrupación por etapa por defecto en Kanban y Lista y sin inclusión del contacto como seguidor en proyectos/tareas internos",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "category": "Project",
    "depends": ["project", "sale_project", "project_status"],
    "data": ["views/project_task_views.xml"],
    "installable": True,
    "auto_install": False,
}
