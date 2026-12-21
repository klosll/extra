# Copyright 2026 KLO Ingeniería Informatica S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = "res.config.settings"

    invoice_report_copies_number = fields.Integer(
        string="Número de copias extra del informe de factura",
        config_parameter="invoice_report_copies_number",
        default=0,
        help="Número de copias adicionales a imprimir del QWeb de factura de cliente. "
             "Valor 1 = 2 copias totales (original + 1 extra). "
             "Sólo se aplica a facturas de cliente (out_invoice).",
    )
