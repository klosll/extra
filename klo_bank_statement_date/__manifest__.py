# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

{
    "name": "KLO - Bank Statement Header Date",
    "version": "18.0.1.0.0",
    "summary": "Restaura fecha de cabecera editable y orden por fecha en extractos bancarios",
    "description": """
Restaura el comportamiento de Odoo 15 para la fecha de cabecera de los extractos
bancarios (account.bank.statement):

- Ordena los extractos por la fecha de cabecera (date), no por la fecha de la
  primera línea (first_line_index).
- Hace editable la fecha de cabecera (date), que en Odoo 18 pasó a ser calculada
  y de solo lectura.
- Recablea la validación de saldos (is_valid) para que compare cada extracto con
  el anterior por fecha de cabecera, evitando que los extractos VISA se marquen
  en rojo por un orden de línea incorrecto.
    """,
    "category": "Accounting/Accounting",
    "license": "AGPL-3",
    "author": "KLO Ingenieria Informatica S.L.L.",
    "website": "https://www.klo.es",
    "depends": ["account"],
    "data": [],
    "installable": True,
    "auto_install": False,
}
