# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3 or later (https://www.gnu.org/licenses/agpl.html).

from markupsafe import Markup

from odoo import _, api, models
from odoo.tools import float_compare


class SaleOrderLine(models.Model):
    _inherit = "sale.order.line"

    # Campos de línea cuyas modificaciones se detallan en el chatter del pedido.
    # La etiqueta que se muestra es la traducción del propio campo (p. ej.
    # "Cantidad", "Precio unitario"), no texto fijo del módulo.
    _klo_chatter_fields = (
        "product_id",
        "product_uom_qty",
        "product_uom",
        "price_unit",
        "discount",
        "tax_id",
    )
    # Precio/cantidad: se comparan y se muestran con la precisión del campo.
    _klo_chatter_float_precision = {
        "product_uom_qty": "Product Unit of Measure",
        "price_unit": "Product Price",
        "discount": "Discount",
    }
    # ``technical_price_unit`` es el campo que envía el cliente cuando
    # ``price_unit`` es readonly en la vista; el precio real se recalcula.
    _klo_chatter_write_fields = frozenset(
        _klo_chatter_fields + ("technical_price_unit",)
    )
    # Contexto para que el core no duplique el aviso de cantidad en pedidos
    # confirmados (ver ``_update_line_quantity``).
    _klo_chatter_suppress_context = "klo_sale_line_chatter_suppress_core_qty_msg"
    # Clave de agregación en ``cr.precommit.data`` (una nota por pedido y
    # transacción, igual que el tracking de campos del core).
    _klo_chatter_data_key = "klo.sale.order.line.chatter"

    @api.model
    def _klo_chatter_enabled(self):
        """Permite desactivar el registro (p. ej. en importaciones masivas)."""
        if self.env.context.get("tracking_disable") or self.env.context.get(
            "mail_notrack"
        ):
            return False
        param = (
            self.env["ir.config_parameter"]
            .sudo()
            .get_param("klo_sale_order_line_chatter.enabled", "True")
        )
        return str(param).lower() in ("1", "true", "t", "yes", "y", "on")

    def _klo_chatter_precision(self, fname):
        return self.env["decimal.precision"].precision_get(
            self._klo_chatter_float_precision.get(fname, "Product Unit of Measure")
        )

    def _klo_chatter_format(self, fname, value):
        """Valor legible para el chatter, con la precisión del campo."""
        field = self._fields[fname]
        if field.type == "float":
            return str(round(value or 0.0, self._klo_chatter_precision(fname)))
        if field.type == "many2one":
            return value.display_name if value else _("(ninguno)")
        if field.type in ("many2many", "one2many"):
            return ", ".join(r.display_name for r in value) if value else _("(ninguno)")
        return str(value) if value else _("(vacío)")

    def _klo_chatter_changed(self, fname, before, after):
        field = self._fields[fname]
        if field.type == "float":
            return bool(
                float_compare(
                    before or 0.0,
                    after or 0.0,
                    precision_digits=self._klo_chatter_precision(fname),
                )
            )
        return before != after

    def _klo_chatter_snapshot(self):
        """Valores previos de las líneas con pedido y producto (no secciones)."""
        return {
            line.id: {fname: line[fname] for fname in self._klo_chatter_fields}
            for line in self
            if line.order_id and not line.display_type
        }

    def _klo_chatter_label(self, fname):
        return self._fields[fname].get_description(self.env)["string"]

    def _klo_chatter_collect(self, snapshot):
        """Acumula los cambios hasta el precommit (una nota por pedido)."""
        data = self.env.cr.precommit.data.setdefault(self._klo_chatter_data_key, {})
        for line in self.filtered(lambda l: l.id in snapshot):
            changes = []
            for fname in self._klo_chatter_fields:
                before, after = snapshot[line.id][fname], line[fname]
                if self._klo_chatter_changed(fname, before, after):
                    changes.append(
                        [
                            fname,
                            self._klo_chatter_label(fname),
                            self._klo_chatter_format(fname, before),
                            self._klo_chatter_format(fname, after),
                        ]
                    )
            if not changes:
                continue
            entry = data.setdefault(line.order_id.id, {}).setdefault(
                line.id,
                {
                    "title": snapshot[line.id]["product_id"].display_name
                    or line.display_name,
                    "changes": [],
                },
            )
            for change in changes:
                previous = next(
                    (c for c in entry["changes"] if c[0] == change[0]), None
                )
                if previous:
                    # Varias escrituras del mismo campo en la transacción:
                    # se conserva el primer valor anterior y el último nuevo.
                    previous[3] = change[3]
                else:
                    entry["changes"].append(change)
            # Contenido del aviso del core/v14 para pedidos confirmados.
            if (
                any(c[0] == "product_uom_qty" for c in changes)
                and line.state == "sale"
                and line.product_type == "consu"
            ):
                entry["delivered"] = line.qty_delivered
                entry["invoiced"] = line.qty_invoiced

    def _klo_chatter_body_v14(self, lines):
        """Formato literal del aviso de la v14 (solo cambios de cantidad)."""
        body = Markup("<b>%s</b><ul>") % _("La cantidad pedida ha sido actualizada.")
        for entry in lines.values():
            _fname, _label, old, new = entry["changes"][0]
            body += Markup("<li> %s: <br/>") % entry["title"]
            body += Markup("%s: %s -&gt; %s<br/>") % (
                _("Cantidad pedida"),
                old,
                new,
            )
            if "delivered" in entry:
                body += Markup("%s: %s<br/>") % (
                    _("Cantidad entregada"),
                    entry["delivered"],
                )
                body += Markup("%s: %s<br/>") % (
                    _("Cantidad facturada"),
                    entry["invoiced"],
                )
            body += Markup("</li>")
        return body + Markup("</ul>")

    def _klo_chatter_body_generic(self, lines):
        """Formato con todos los campos cambiados (precio, descuento, etc.)."""
        separator = Markup(
            '<span class="o_Message_trackingValueSeparator" title="%s">→</span>'
        ) % _("Modificado")
        body = Markup("")
        for entry in lines.values():
            body += Markup("<li>%s:<ul>") % entry["title"]
            for _fname, label, old, new in entry["changes"]:
                body += Markup("<li>%s: %s %s %s</li>") % (
                    label,
                    old,
                    separator,
                    new,
                )
            if "delivered" in entry:
                body += Markup("<li>%s: %s</li>") % (
                    _("Cantidad entregada"),
                    entry["delivered"],
                )
                body += Markup("<li>%s: %s</li>") % (
                    _("Cantidad facturada"),
                    entry["invoiced"],
                )
            body += Markup("</ul></li>")
        return (
            Markup("<b>%s</b><ul>") % _("Líneas del pedido modificadas")
            + body
            + Markup("</ul>")
        )

    @api.model
    def _klo_chatter_finalize(self):
        """Publica, al final de la transacción, una nota por pedido afectado."""
        data = self.env.cr.precommit.data.pop(self._klo_chatter_data_key, {})
        SaleOrder = self.env["sale.order"]
        for order_id, lines in data.items():
            order = SaleOrder.browse(order_id).exists()
            if not order:
                continue
            # Si solo ha cambiado la cantidad se reproduce exactamente el
            # mensaje de la v14; en los demás casos, el formato detallado.
            only_qty = all(
                all(change[0] == "product_uom_qty" for change in entry["changes"])
                for entry in lines.values()
            )
            body = (
                self._klo_chatter_body_v14(lines)
                if only_qty
                else self._klo_chatter_body_generic(lines)
            )
            order.message_post(
                body=body,
                message_type="notification",
                subtype_xmlid="mail.mt_note",
            )

    def write(self, values):
        # Sin campos de interés, o con el seguimiento desactivado, no se
        # intercepta nada: se deja intacto el comportamiento del core.
        if not self._klo_chatter_write_fields.intersection(values) or not (
            self._klo_chatter_enabled()
        ):
            return super().write(values)
        snapshot = self._klo_chatter_snapshot()
        if not snapshot:
            return super().write(values)
        self = self.with_context(**{self._klo_chatter_suppress_context: True})
        result = super().write(values)
        # Igual que mail.thread._track_finalize: se agregan los cambios y se
        # publican en el precommit para generar una sola nota por pedido.
        if not self.env.cr.precommit.data.get(self._klo_chatter_data_key):
            self.env.cr.precommit.add(self._klo_chatter_finalize)
        self._klo_chatter_collect(snapshot)
        return result

    def _update_line_quantity(self, values):
        # El core solo avisa de cantidad en líneas de pedidos confirmados. Lo
        # sustituimos por nuestro mensaje (que además cubre precio, descuento,
        # producto... y funciona en presupuestos) para no duplicar notas.
        if self.env.context.get(self._klo_chatter_suppress_context):
            return
        return super()._update_line_quantity(values)
