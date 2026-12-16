# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).


def post_init_hook(env):
    """Fija ``create_backorder = 'never'`` en los tipos de picking de ruta.

    En Odoo 18 el campo ``stock.picking.type.create_backorder`` (default ``'ask'``)
    decide si al validar un albarán se muestra el wizard "¿Crear entrega parcial?".
    Al ponerlo en ``'never'``, ``stock.picking.button_validate()`` valida esos
    pickings con ``cancel_backorder=True``, cancelando automáticamente el
    remanente sin preguntar (comportamiento equivalente al flujo de Odoo 14).

    El ciclo de ruta completo lo forman los tipos cuyo nombre contiene "Camion"
    o "Camión": "Carga Camion" (internal), "Expedicion Camion" (outgoing),
    "Devolución camión ruta" (incoming) y "Descarga Camion" (internal).
    ``name`` es un campo traducible almacenado como jsonb, por lo que se filtra
    con SQL sobre la columna ``name`` casteada a texto.
    """
    cr = env.cr
    cr.execute(
        """
        SELECT id
        FROM stock_picking_type
        WHERE name::text ILIKE '%camion%'
           OR name::text ILIKE '%camión%'
        """
    )
    type_ids = [row[0] for row in cr.fetchall()]
    if type_ids:
        env["stock.picking.type"].browse(type_ids).write(
            {"create_backorder": "never"}
        )
