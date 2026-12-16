# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import models


class MailThread(models.AbstractModel):
    _inherit = "mail.thread"

    def _notify_get_recipients(self, message, msg_vals, **kwargs):
        """Excluye seguidores cuando el envío solo admite destinatarios."""
        recipients = super()._notify_get_recipients(message, msg_vals, **kwargs)
        if self.env.context.get("mail_notify_recipients_only"):
            pids = (
                msg_vals.get("partner_ids", [])
                if msg_vals
                else message.partner_ids.ids
            )
            recipients = [r for r in recipients if r["id"] in pids]
        return recipients
