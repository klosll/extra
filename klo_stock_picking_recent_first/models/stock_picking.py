# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
from odoo import models


class StockPicking(models.Model):
    _inherit = "stock.picking"

    # HT02705. En v14 el módulo custom_p (avz-odoo-addons) fijaba en
    # stock.picking el _order "custom_date_done desc, priority desc,
    # scheduled_date asc, id desc". custom_p NO está instalado en v18 (su
    # button_validate usa APIs que ya no existen en el core), así que se
    # aplicaba el _order del core ("priority desc, scheduled_date asc, id desc"),
    # que ordena por fecha prevista ASCENDENTE: al entrar por los recuadros del
    # resumen de inventario salía primero el albarán más antiguo
    # (PR/PROCOX//00265, de 2025).
    #
    # Se ordena por FECHA DE CREACIÓN descendente, como en las listas de ventas
    # de HT02705, y no por "Fecha realizado" (custom_date_done): los albaranes
    # que aún no están validados no tienen esa fecha, y son justo los que el
    # cliente quiere ver primero cuando son los más recientes. create_date es
    # el sello técnico de creación (inmutable y siempre informado, a diferencia
    # del campo date, "Fecha de Creación", que es editable).
    #
    # Al ser a nivel de modelo afecta a todos los tipos de operación y a todas
    # las vistas/acciones que no traigan su propio default_order (la acción del
    # recuadro usa la vista 2101, sin default_order). id desc desempata los
    # creados en el mismo instante poniendo primero el más nuevo.
    _order = "create_date desc, id desc"
