from odoo import api, models


class ProjectProject(models.Model):
    _inherit = "project.project"

    @api.onchange("reinvoiced_sale_order_id")
    def _onchange_reinvoiced_sale_order_id(self):
        # Busca la primera línea de servicio del pedido para evitar el constraint
        # de sale_timesheet que exige que la línea vinculada sea de tipo servicio.
        for project in self:
            sale_line = False
            if not project.sale_line_id and project.reinvoiced_sale_order_id.order_line:
                sale_line = project.reinvoiced_sale_order_id.order_line.filtered(
                    lambda line: line.product_id.type == "service"
                )[:1]
            if sale_line:
                project.sale_line_id = sale_line
            elif not project.sale_line_id:
                project.sale_line_id = False
