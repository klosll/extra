# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ProjectProject(models.Model):
    _inherit = "project.project"

    # KLO. Proyectos de uso interno: la visibilidad por defecto pasa a
    # "Todos los usuarios internos" (employees) en lugar de "portal", para que
    # el contacto (cliente) no acceda por portal ni se suscriba como seguidor
    # al crear el proyecto.
    privacy_visibility = fields.Selection(default="employees")
