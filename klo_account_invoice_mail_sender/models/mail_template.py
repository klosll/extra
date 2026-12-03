# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
from odoo import api, models

_INVOICE_TEMPLATE_XMLID = "account.email_template_edi_invoice"
_FORCE_CURRENT_USER_SIGNATURE = "_klo_force_current_user_signature"
_INVOICE_USER_SIGNATURE = "object.invoice_user_id.signature"
_CURRENT_USER_SIGNATURE = "user.signature"


class MailTemplate(models.Model):
    _inherit = "mail.template"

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
        """Marca solo el cuerpo de la plantilla de factura para cambiar su firma."""
        force_current_user_signature = False
        if field == "body_html":
            invoice_template = self.env.ref(
                _INVOICE_TEMPLATE_XMLID, raise_if_not_found=False
            )
            force_current_user_signature = bool(
                invoice_template and self.id == invoice_template.id
            )
            if force_current_user_signature:
                options = dict(options or {})
                options[_FORCE_CURRENT_USER_SIGNATURE] = True

        try:
            return super()._render_field(
                field,
                res_ids,
                engine=engine,
                compute_lang=compute_lang,
                set_lang=set_lang,
                add_context=add_context,
                options=options,
            )
        finally:
            if force_current_user_signature:
                # El núcleo actualiza las opciones del campo; se retira el marcador
                # para que no se propague a renders posteriores de otras plantillas.
                self._fields[field].render_options.pop(
                    _FORCE_CURRENT_USER_SIGNATURE, None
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
        if options and _FORCE_CURRENT_USER_SIGNATURE in options:
            options = dict(options)
            force_current_user_signature = options.pop(
                _FORCE_CURRENT_USER_SIGNATURE
            )
            if force_current_user_signature and isinstance(template_src, str):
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
