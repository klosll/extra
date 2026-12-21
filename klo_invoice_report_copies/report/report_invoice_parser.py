# Copyright 2026 KLO Ingeniería Informatica S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import models, api


class ReportInvoiceCopies(models.AbstractModel):
    _inherit = "report.account.report_invoice"

    @api.model
    def _get_report_values(self, docids, data=None):
        """Inyecta copies_number y copies_range al contexto QWeb del informe de factura.

        Lee el parámetro de sistema invoice_report_copies_number y calcula:
            total_copies = 1 + valor_parametro
        Ejemplo: valor 1 → 2 copias totales (original + 1 extra).
        Sólo se aplican múltiples copias a facturas de cliente (out_invoice).
        Para otros tipos de movimiento se fuerza una sola copia.
        """
        rslt = super()._get_report_values(docids, data)

        docs = rslt.get("docs") or self.env["account.move"].browse(docids or [])

        # Leer parámetro de sistema (valor por defecto "0": solo la copia original)
        param_value = self.env["ir.config_parameter"].sudo().get_param(
            "invoice_report_copies_number", "0"
        )
        try:
            copies_extra = int(param_value)
        except (ValueError, TypeError):
            copies_extra = 0
        copies_extra = max(copies_extra, 0)
        total_copies = 1 + copies_extra

        # Sólo múltiples copias para facturas de cliente (out_invoice)
        if docs and all(doc.move_type == "out_invoice" for doc in docs):
            rslt["copies_number"] = total_copies
            rslt["copies_range"] = list(range(total_copies))
        else:
            rslt["copies_number"] = 1
            rslt["copies_range"] = [0]

        return rslt
