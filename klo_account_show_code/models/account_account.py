from odoo import api, models
from odoo.osv import expression


class AccountAccount(models.Model):
    _inherit = 'account.account'

    @api.depends_context('company')
    @api.depends('placeholder_code')
    def _compute_display_name(self):
        for account in self:
            account.display_name = (
                f"{account.placeholder_code} {account.name}"
                if account.placeholder_code
                else account.name
            )

    @api.model
    def _search_display_name(self, operator, value):
        name = value or ''
        if operator in ('=', '!='):
            domain = ['|', ('placeholder_code', '=ilike', name.split(' ')[0]), ('name', operator, name)]
        else:
            domain = ['|', ('placeholder_code', '=ilike', name.split(' ')[0] + '%'), ('name', operator, name)]
        if operator in expression.NEGATIVE_TERM_OPERATORS:
            domain = ['&', '!'] + domain[1:]
        return domain
