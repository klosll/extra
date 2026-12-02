# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import models

# Cuerpo del correo de factura en español (es_ES).
# Debe ser una copia fiel del body_html en inglés de data/mail_template_data.xml,
# con la MISMA condición t-elif="object.payment_mode_id.is_bank_transfer".
_BODY_ES_ES = """<div style="margin: 0px; padding: 0px;">
    <p style="margin: 0px; padding: 0px; font-size: 13px;">
        Estimado/a
        <t t-if="object.partner_id.parent_id">
            <t t-out="object.partner_id.name or ''">Brandon Freeman</t> (<t t-out="object.partner_id.parent_id.name or ''">Azure Interior</t>):
        </t>
        <t t-else="">
            <t t-out="object.partner_id.name or ''">Brandon Freeman</t>,
        </t>
        <br/><br/>
        Ésta es su
        <t t-if="object.name">
            factura <span style="font-weight:bold;" t-out="object.name or ''">INV/2021/05/0005</span>
        </t>
        <t t-else="">
            factura
        </t>
        <t t-if="object.invoice_origin">
            (con referencia: <t t-out="object.invoice_origin or ''">SUB003</t>)
        </t>
        con un importe total de <span style="font-weight:bold;" t-out="format_amount(object.amount_total, object.currency_id) or ''">143 750,00 €</span>
        de <t t-out="object.company_id.name or ''">SuCompañía</t>.
        <t t-if="object.payment_state in ('paid', 'in_payment')">
             Esta factura ya está pagada.
        </t>
        <t t-elif="object.payment_mode_id.is_bank_transfer">
             Realice su pago lo más pronto posible.
            <t t-if="object.payment_reference">
                <br/><br/>
                Utilice la siguiente referencia para realizar su pago: <strong t-out="object.payment_reference or ''">INV/2021/05/0005</strong>
                <t t-if="object.partner_bank_id">
                    en la cuenta <strong t-out="object.partner_bank_id.acc_number"/>
                </t>
                .
            </t>
        </t>
        <t t-if="hasattr(object, 'timesheet_count') and object.timesheet_count">
            <br/><br/>
            Puede revisar sus sus partes de hojas <a t-att-href="'/my/timesheets?search_in=invoice&amp;search=%s' % object.name">desde el portal</a>.
        </t>
        <br/><br/>
        No dude en contactarnos si tiene alguna pregunta.
        <t t-if="not is_html_empty(object.invoice_user_id.signature)" data-o-mail-quote-container="1">
            <br/><br/>
            <t t-out="object.invoice_user_id.signature or ''" data-o-mail-quote="1">--<br data-o-mail-quote="1"/>Mitchell Admin</t>
        </t>
    </p>
</div>
            """


class MailTemplate(models.Model):
    _inherit = "mail.template"

    def _apply_transfer_note_es_translation(self):
        self.update_field_translations("body_html", {"es_ES": _BODY_ES_ES})
        return True
