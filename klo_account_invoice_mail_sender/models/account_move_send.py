# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import api, models


class AccountMoveSend(models.AbstractModel):
    _inherit = "account.move.send"

    @api.model
    def _get_mail_default_field_value_from_template(
        self, mail_template, lang, move, field, **kwargs
    ):
        """Renderiza la plantilla como el usuario que lanzó el envío."""
        author_user_id = (move.sending_data or {}).get("author_user_id")
        if author_user_id and self.env["res.users"].sudo().browse(author_user_id).exists():
            mail_template = mail_template.with_env(
                self.env(user=author_user_id, su=self.env.su)
            )
        return super()._get_mail_default_field_value_from_template(
            mail_template, lang, move, field, **kwargs
        )

    @api.model
    def _send_mail(self, move, mail_template, **kwargs):
        """Limita las notificaciones del correo a sus destinatarios explícitos."""
        move = move.with_context(mail_notify_recipients_only=True)
        return super()._send_mail(move, mail_template, **kwargs)
