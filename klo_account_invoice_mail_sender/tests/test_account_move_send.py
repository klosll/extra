# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import Command
from odoo.addons.account.tests.common import AccountTestInvoicingCommon
from odoo.addons.mail.tests.common import MailCommon
from odoo.tests import tagged


@tagged("post_install", "-at_install")
class TestKloAccountInvoiceMailSender(AccountTestInvoicingCommon, MailCommon):

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner_a.write({
            "email": "klo_customer_a@example.com",
            "invoice_sending_method": "email",
        })
        cls.partner_b.write({
            "email": "klo_customer_b@example.com",
            "invoice_sending_method": "email",
        })
        cls.sender_user = cls.env.user
        cls.sender_user.write({
            "email": "klo_sender@example.com",
            "signature": "<p>Firma del usuario que envía</p>",
        })
        cls.internal_follower = cls.env["res.users"].with_context(
            **cls._test_context
        ).create({
            "name": "Seguidor interno de facturas",
            "login": "klo_invoice_internal_follower",
            "email": "klo_invoice_internal_follower@example.com",
            "notification_type": "email",
            "company_id": cls.env.company.id,
            "company_ids": [Command.set(cls.env.company.ids)],
            "groups_id": [Command.set([cls.env.ref("base.group_user").id])],
        })

    def _create_posted_invoice(self, partner):
        return self.init_invoice(
            "out_invoice", partner=partner, amounts=[1000], post=True
        )

    def _subscribe_internal_follower(self, invoices):
        """Suscribe al seguidor al subtipo usado por el correo de factura."""
        invoices.message_subscribe(
            partner_ids=self.internal_follower.partner_id.ids,
            subtype_ids=[self.env.ref("mail.mt_comment").id],
        )

    def _assert_only_customer_notified(self, invoice, previous_message_ids):
        """Comprueba destinatarios y notificaciones del nuevo correo de factura."""
        domain = [
            ("model", "=", "account.move"),
            ("res_id", "=", invoice.id),
            ("message_type", "=", "comment"),
            ("subtype_id", "=", self.env.ref("mail.mt_comment").id),
        ]
        if previous_message_ids:
            domain.append(("id", "not in", previous_message_ids))
        messages = self.env["mail.message"].search(domain)
        self.assertEqual(len(messages), 1)

        message = messages[0]
        self.assertEqual(message.partner_ids, invoice.partner_id)
        self.assertEqual(
            message.notification_ids.res_partner_id,
            invoice.partner_id,
            "Solo el cliente debe recibir una notificación del correo de factura",
        )
        self.assertNotIn(
            self.internal_follower.partner_id,
            message.notification_ids.res_partner_id,
        )
        return message

    def test_single_send_notifies_only_recipients(self):
        """El envío síncrono no notifica al seguidor interno."""
        invoice = self._create_posted_invoice(self.partner_a)
        self._subscribe_internal_follower(invoice)
        previous_message_ids = invoice.message_ids.ids
        wizard = self.env["account.move.send.wizard"].with_context(
            active_model="account.move", active_ids=invoice.ids
        ).create({"sending_methods": ["email"]})

        with self.mock_mail_gateway(mail_unlink_sent=False):
            wizard.action_send_and_print()

        message = self._assert_only_customer_notified(
            invoice, previous_message_ids
        )
        self.assertEqual(message.email_from, self.sender_user.email_formatted)
        self.assertEqual(message.author_id, self.sender_user.partner_id)

    def test_batch_send_notifies_only_recipients_and_uses_sender(self):
        """El cron excluye seguidores y conserva remitente, autor y firma."""
        invoices = (
            self._create_posted_invoice(self.partner_a)
            + self._create_posted_invoice(self.partner_b)
        )
        self._subscribe_internal_follower(invoices)
        previous_message_ids = {
            invoice.id: invoice.message_ids.ids for invoice in invoices
        }
        wizard = self.env["account.move.send.batch.wizard"].with_context(
            active_model="account.move", active_ids=invoices.ids
        ).create({})

        with self.mock_mail_gateway(mail_unlink_sent=False):
            wizard.action_send_and_print()
            self.assertTrue(all(invoice.sending_data for invoice in invoices))
            # Simula la identidad del planificador, distinta de quien lanzó el envío.
            self.env.ref("account.ir_cron_account_move_send").with_user(
                self.user_root
            ).method_direct_trigger()

        for invoice in invoices:
            with self.subTest(invoice=invoice.display_name):
                self.assertFalse(invoice.sending_data)
                message = self._assert_only_customer_notified(
                    invoice, previous_message_ids[invoice.id]
                )
                self.assertEqual(
                    message.email_from, self.sender_user.email_formatted
                )
                self.assertEqual(message.author_id, self.sender_user.partner_id)
                self.assertIn("Firma del usuario que envía", message.body)
