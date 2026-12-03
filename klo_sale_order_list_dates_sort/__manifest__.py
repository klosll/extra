# -*- coding: utf-8 -*-
# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html).
{
    "name": "KLO Ventas - Orden por fecha reciente y 4 fechas en las listas",
    "version": "18.0.1.0.0",
    "summary": "Presupuestos y pedidos de más reciente a más antiguo, con las "
               "4 fechas de la v14 visibles (creación, presupuesto, pedido y entrega)",
    "description": """
        HT02705

        En la v14, ``sale_order_usability`` fijaba ``default_order="create_date
        desc"`` en las vistas de lista de presupuestos y de pedidos de venta, de
        forma que al entrar en Ventas los presupuestos salían del más reciente
        al más antiguo. En la migración a v18 esas vistas heredadas se
        perdieron, y la vista de presupuestos con onboarding
        (``sale.view_quotation_tree_with_onboarding``, usada por el primer menú
        de Ventas) conservó únicamente el ``default_order`` de
        ``custom_sale_order_type_route``
        (``partner_distribution_sequence, name``), que ordena por número y pone
        primero el presupuesto más antiguo.

        Además, en la v14 se mostraban 4 columnas de fecha en la lista:
        Fecha de Creación, Fecha del presupuesto, Fecha de pedido y
        Fecha de entrega. En v18 ``commitment_date`` (Fecha de entrega) está
        ``optional="hide"``, y la lista de pedidos no incluye ``create_date``.

        Este módulo restaura el comportamiento de la v14 en las listas de
        presupuestos y de pedidos de venta:

        * Orden por ``create_date desc`` (más reciente primero), con prioridad
          superior a la del ``default_order`` de
          ``custom_sale_order_type_route``.
        * Las 4 fechas visibles por defecto (``create_date``, ``quotation_date``,
          ``date_order`` y ``commitment_date``), con el widget de fecha igual que
          en v14. ``expected_date`` (Fecha prevista) sigue oculta y se puede
          activar desde el desplegable de columnas.
    """,
    "author": "KLO Ingeniería Informática S.L.L.",
    "website": "https://www.klo.es",
    "category": "Sales",
    "license": "AGPL-3",
    "depends": [
        "sale",
        "sale_order_usability",
        "sale_order_quotation_date",
    ],
    "data": [
        "views/sale_order_views.xml",
    ],
    "installable": True,
    "application": False,
    "auto_install": False,
}
