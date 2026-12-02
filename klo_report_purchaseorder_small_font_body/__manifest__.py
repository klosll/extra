# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).
{
    'name': 'KLO - Purchase Order report small font body',
    'version': '18.0.0.1.0',
    'summary': 'Purchase Order report body with smaller font size for more compact printing',
    'description': 'Se auto-crea el Parámetro de sistema: klo.purchaseorder_report_small_font_body con valor 10 por defecto',
    'category': 'Purchases',
    'license': 'AGPL-3',
    'author': 'KLO Ingenieria Informatica S.L.L.',
    'website': 'https://www.klo.es',
    'depends': ['purchase'],
    'data': [
        'data/ir_config_parameter_data.xml',
        'reports/purchase_order_templates.xml',
    ],
    'installable': True,
    'auto_install': False,
}
