# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, models


class ProjectTask(models.Model):
    _inherit = "project.task"

    @api.depends('parent_id.partner_id', 'project_id')
    def _compute_partner_id(self):
        # KLO. Solo autocompletamos el cliente desde el proyecto o la tarea
        # padre cuando está vacío. Nunca lo borramos, lo que permite:
        #   - tareas con cliente pero sin proyecto,
        #   - cliente seleccionable en proyectos no facturables.
        for task in self:
            if not task.partner_id:
                task.partner_id = self._get_default_partner_id(task.project_id, task.parent_id)

    def _message_get_suggested_recipients(self):
        recipients = super()._message_get_suggested_recipients()
        # KLO. Proyectos/tareas de uso interno: no sugerir al cliente como
        # destinatario para evitar que se suscriba y reciba notificaciones.
        if self.partner_id:
            recipients = [
                recipient for recipient in recipients
                if recipient.get('partner_id') != self.partner_id.id
            ]
        return recipients
