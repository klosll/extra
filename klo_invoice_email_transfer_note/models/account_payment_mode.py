# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import fields, models


class AccountPaymentMode(models.Model):
    _inherit = "account.payment.mode"

    is_bank_transfer = fields.Boolean(
        string="Es transferencia bancaria",
        default=False,
        help="Marca los modos de pago de tipo transferencia para que el correo de factura muestre las instrucciones de pago con la referencia.",
    )
