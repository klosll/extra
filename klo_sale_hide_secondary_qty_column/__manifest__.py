# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    'name': 'KLO - Sale order report hide secondary qty column',
    'version': '18.0.0.1.0',
    'summary': 'Oculta la columna de cantidad secundaria en el informe de pedido/presupuesto de venta',
    'description': 'Oculta la columna de cantidad secundaria (secondary_uom_id / Second. Qty) '
                   'del informe QWeb de pedido y presupuesto de venta en Odoo 18. '
                   'El módulo hereda la plantilla sale.report_saleorder_document y aplica '
                   't-if="False" a la cabecera y a las celdas de la columna de unidad secundaria.',
    'category': 'Sales/Sales',
    "license": "AGPL-3",
    'author': 'KLO Ingenieria Informatica S.L.L.',
    'website': 'https://www.klo.es',
    'depends': ['sale', 'sale_order_secondary_unit'],
    'data': [
        "reports/report_saleorder_document.xml",
    ],
    "installable": True,
    "auto_install": False,
}
