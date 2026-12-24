# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import api, fields, models


class AccountBankStatement(models.Model):
    _inherit = "account.bank.statement"

    # En v15 el orden era "date desc, id desc". Odoo 18 lo cambió a
    # "first_line_index desc" (fecha de la primera línea). Recuperamos el orden
    # por fecha de cabecera.
    _order = "date desc, id desc"

    # La fecha de cabecera vuelve a ser editable (en v18 es calculada y de solo
    # lectura). Se sigue autocompletando desde las líneas solo si no está fijada.
    date = fields.Date(
        compute="_compute_date_index",
        store=True,
        readonly=False,
        index=True,
    )

    @api.depends("line_ids.internal_index", "line_ids.state")
    def _compute_date_index(self):
        for stmt in self:
            sorted_lines = stmt.line_ids.filtered("internal_index").sorted("internal_index")
            stmt.first_line_index = sorted_lines[:1].internal_index
            # Solo autocompleta la fecha desde las líneas si aún no se ha fijado
            # manualmente, para permitir corregirla como en v15 sin que se
            # sobreescriba al recalcular.
            if not stmt.date:
                stmt.date = sorted_lines.filtered(lambda l: l.state == "posted")[-1:].date

    @api.depends("balance_start", "balance_end", "balance_end_real", "journal_id", "date")
    def _compute_is_valid(self):
        # Misma lógica que el núcleo, pero añadiendo "date" y "journal_id" a las
        # dependencias para que is_valid se recalcule al cambiar la fecha.
        if len(self) == 1:
            self.is_valid = self._get_statement_validity()
        else:
            invalids = self.filtered(lambda s: s.id in self._get_invalid_statement_ids())
            invalids.is_valid = False
            (self - invalids).is_valid = True

    def _get_statement_validity(self):
        """Compara balance_start con el balance final del extracto anterior,
        encadenando por fecha de cabecera (en lugar de first_line_index)."""
        self.ensure_one()
        if not self.date:
            return True
        domain = [("journal_id", "=", self.journal_id.id)]
        if isinstance(self.id, int):
            # Registro guardado: se añade tiebreaker por id para extractos con
            # la misma fecha.
            domain += [
                "|",
                ("date", "<", self.date),
                "&",
                ("date", "=", self.date),
                ("id", "<", self.id),
            ]
        else:
            # Registro nuevo (NewId) durante un onchange: no se puede comparar
            # por id (no es entero). Se usa solo la fecha.
            domain.append(("date", "<", self.date))
        previous = self.search(domain, order="date DESC, id DESC", limit=1)
        return (
            not previous
            or self.currency_id.compare_amounts(
                self.balance_start, previous.balance_end_real
            )
            == 0
        )

    def _get_invalid_statement_ids(self, all_statements=None):
        """Devuelve los extractos inválidos encadenando por fecha de cabecera
        (misma lógica SQL del núcleo, cambiando el ORDER BY a date, id)."""
        self.env["account.bank.statement.line"].flush_model(
            ["statement_id", "internal_index"]
        )
        self.env["account.bank.statement"].flush_model(
            ["balance_start", "balance_end_real", "date"]
        )

        self.env.cr.execute(
            """
                 WITH statements AS (
                         SELECT st.id,
                                st.balance_start,
                                st.journal_id,
                                LAG(st.balance_end_real) OVER (
                                    PARTITION BY st.journal_id
                                        ORDER BY st.date, st.id
                                ) AS prev_balance_end_real,
                                currency.decimal_places
                           FROM account_bank_statement st
                      LEFT JOIN res_company co ON st.company_id = co.id
                      LEFT JOIN account_journal j ON st.journal_id = j.id
                      LEFT JOIN res_currency currency
                             ON COALESCE(j.currency_id, co.currency_id) = currency.id
                           WHERE st.date IS NOT NULL
                           {all_statements_clause}
                      )
               SELECT id
                 FROM statements
                WHERE prev_balance_end_real IS NOT NULL
                  AND ROUND(prev_balance_end_real, decimal_places)
                      != ROUND(balance_start, decimal_places)
                  {ids_clause};
            """.format(
                all_statements_clause=(
                    "" if all_statements else "AND st.journal_id IN %(journal_ids)s"
                ),
                ids_clause=("" if all_statements else "AND id IN %(ids)s"),
            ),
            {
                "journal_ids": tuple(set(self.journal_id.ids)),
                "ids": tuple(self.ids),
            },
        )
        res = self.env.cr.fetchall()
        return [r[0] for r in res]
