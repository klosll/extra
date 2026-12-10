# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    # HT02705. En v14 el módulo custom_p (avz-odoo-addons) fijaba este _order:
    #     "custom_date_done desc, priority desc, scheduled_date asc, id desc"
    # custom_p NO está instalado en v18 (su button_validate usa APIs que ya no
    # existen en el core), así que se aplicaba el _order del core de Odoo 18
    # ("priority desc, scheduled_date asc, id desc"), que ordena por fecha
    # prevista ASCENDENTE. Al entrar por los recuadros del resumen de inventario
    # salía primero el albarán más antiguo (p. ej. PR/PROCOX//00265, de 2025).
    #
    # Se restaura únicamente el orden de v14: primero los de "Fecha realizado"
    # (custom_date_done, campo de stock_picking_date_done) más reciente, y se
    # conservan los desempates del core. Al ser a nivel de modelo, afecta a
    # todos los tipos de operación y a todas las vistas/acciones que no traigan
    # su propio default_order (la acción del recuadro usa la vista 2101, sin
    # default_order).
    _order = "custom_date_done desc, priority desc, scheduled_date asc, id desc"
