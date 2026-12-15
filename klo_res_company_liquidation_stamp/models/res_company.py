# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import fields, models


class ResCompany(models.Model):
    _inherit = "res.company"

    certificate_stamp = fields.Binary(string="Certificate Stamp")
    aves_de_espana_stamp = fields.Binary(string="Aves de España Stamp")
    liquidation_stamp = fields.Binary(string="Liquidation Stamp")
