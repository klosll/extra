# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class AccountAnalyticLine(models.Model):
    _inherit = "account.analytic.line"

    # Redefinimos el related del módulo OCA hr_timesheet_task_stage para que
    # la visibilidad de los botones siga el ESTADO de la tarea y no su etapa.
    is_task_closed = fields.Boolean(related="task_id.is_closed", string="Tarea cerrada")

    def action_open_task(self):
        """Reabre la tarea: su estado pasa a 'En curso'."""
        for line in self.filtered("task_id"):
            line.task_id.write({"state": "01_in_progress"})

    def action_close_task(self):
        """Cierra la tarea: su estado pasa a 'Hecho' (antes se movía la etapa)."""
        for line in self.filtered("task_id"):
            line.task_id.write({"state": "1_done"})
