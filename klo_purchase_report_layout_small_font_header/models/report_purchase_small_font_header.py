# Copyright 2026 KLO Ingeniería Informatica S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models, api


class ReportPurchaseSmallFontHeader(models.AbstractModel):
    _inherit = "ir.actions.report"

    @api.model
    def _render_qweb_html(self, report_ref, docids, data=None):
        """Inyecta purchase_header_font_size al contexto QWeb leyendo el parámetro de
        sistema klo.report_layout_small_font_header_purchase."""
        data = dict(data or {})
        data.setdefault(
            "purchase_header_font_size",
            self.env["ir.config_parameter"].sudo().get_param(
                "klo.report_layout_small_font_header_purchase", "12"
            ),
        )
        return super()._render_qweb_html(report_ref, docids, data=data)
