# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import api, models

_INVOICE_TEMPLATE_XMLID = "account.email_template_edi_invoice"
_FORCE_CURRENT_USER_SIGNATURE = "_klo_force_current_user_signature"
_INVOICE_USER_SIGNATURE = "object.invoice_user_id.signature"
_CURRENT_USER_SIGNATURE = "user.signature"


class MailTemplate(models.Model):
    _inherit = "mail.template"

    def _klo_clear_invoice_dynamic_reports(self):
        """Vacía report_template_ids de la plantilla de factura en cada actualización.

        El xmlid core ``account.email_template_edi_invoice`` es noupdate, por lo que
        Odoo ignora la reescritura del registro en ``-u``. Esta función se invoca
        desde el XML de datos (las <function> sí se ejecutan en cada actualización)
        y garantiza que el correo de factura no lleve PDFs dinámicos duplicados.
        """
        self.report_template_ids = [(5, 0, 0)]

    def _render_field(
        self,
        field,
        res_ids,
        engine="inline_template",
        compute_lang=False,
        set_lang=False,
        add_context=None,
        options=None,
    ):
        """Marca solo el cuerpo de la plantilla de factura para cambiar su firma.

        El marcador viaja por el contexto del render (no por ``options``, que el
        núcleo mezcla con ``self._fields[field].render_options``, un dict
        compartido a nivel de campo), evitando contaminar renders de otras
        plantillas y el riesgo de condiciones de carrera.
        """
        if field == "body_html":
            invoice_template = self.env.ref(
                _INVOICE_TEMPLATE_XMLID, raise_if_not_found=False
            )
            if invoice_template and self.id == invoice_template.id:
                self = self.with_context(**{_FORCE_CURRENT_USER_SIGNATURE: True})
        return super()._render_field(
            field,
            res_ids,
            engine=engine,
            compute_lang=compute_lang,
            set_lang=set_lang,
            add_context=add_context,
            options=options,
        )

    @api.model
    def _render_template(
        self,
        template_src,
        model,
        res_ids,
        engine="inline_template",
        add_context=None,
        options=None,
    ):
        """Usa la firma del usuario actual sin modificar la plantilla almacenada."""
        if self.env.context.get(_FORCE_CURRENT_USER_SIGNATURE) and isinstance(
            template_src, str
        ):
            template_src = template_src.replace(
                _INVOICE_USER_SIGNATURE, _CURRENT_USER_SIGNATURE
            )
        return super()._render_template(
            template_src,
            model,
            res_ids,
            engine=engine,
            add_context=add_context,
            options=options,
        )
