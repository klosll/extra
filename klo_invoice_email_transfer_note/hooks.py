# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


def post_init_hook(env):
    env["account.payment.mode"].search([("name", "ilike", "%transferencia%")]).write(
        {"is_bank_transfer": True}
    )
