# Copyright 2026 KLO Ingeniería Informática S.L.L.
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestKloTimesheetTasks(TransactionCase):
    def setUp(self):
        super().setUp()
        # El proyecto se crea con una cuenta analítica EXPLÍCITA: otros módulos
        # instalados (p. ej. klo_xf_sale_project) exigen indicar una cuenta analítica
        # existente y bloquean su auto-creación.
        plan = self.env.ref("analytic.analytic_plan_projects", raise_if_not_found=False)
        if not plan:
            plan = self.env["account.analytic.plan"].create({"name": "Proyectos"})
        self.analytic_account = self.env["account.analytic.account"].create({
            "name": "Cuenta analítica de prueba",
            "plan_id": plan.id,
        })
        self.project = self.env["project.project"].create({
            "name": "Proyecto de prueba",
            "account_id": self.analytic_account.id,
        })
        self.stage_open = self.env["project.task.type"].create(
            {"name": "En curso", "fold": False, "project_ids": [(6, 0, self.project.ids)]}
        )
        # Etapa plegada disponible: permite comprobar que cerrar la tarea NO la mueve de etapa.
        self.stage_folded = self.env["project.task.type"].create(
            {"name": "Terminado", "fold": True, "project_ids": [(6, 0, self.project.ids)]}
        )
        self.task = self.env["project.task"].create(
            {
                "name": "Tarea de prueba",
                "project_id": self.project.id,
                "stage_id": self.stage_open.id,
            }
        )
        self.employee = self.env["hr.employee"].create({"name": "Empleado de prueba"})
        self.line = self.env["account.analytic.line"].create(
            {
                "name": "Línea de prueba",
                "task_id": self.task.id,
                "employee_id": self.employee.id,
            }
        )

    def test_close_task_sets_state_done(self):
        self.assertEqual(self.task.state, "01_in_progress")
        self.assertFalse(self.line.is_task_closed)
        self.line.action_close_task()
        self.assertEqual(self.task.state, "1_done")
        self.assertTrue(self.line.is_task_closed)
        self.assertEqual(self.task.stage_id, self.stage_open)

    def test_open_task_sets_state_in_progress(self):
        self.task.write({"state": "1_done"})
        self.assertTrue(self.line.is_task_closed)
        self.line.action_open_task()
        self.assertEqual(self.task.state, "01_in_progress")
        self.assertFalse(self.line.is_task_closed)
        self.assertEqual(self.task.stage_id, self.stage_open)

    def test_toggle_task_stage_follows_state(self):
        self.line.action_toggle_task_stage()
        self.assertEqual(self.task.state, "1_done")
        self.assertTrue(self.line.is_task_closed)
        self.line.action_toggle_task_stage()
        self.assertEqual(self.task.state, "01_in_progress")
        self.assertFalse(self.line.is_task_closed)
        self.assertEqual(self.task.stage_id, self.stage_open)

    def test_reopen_from_folded_stage_keeps_stage(self):
        # Cerrar/reabrir por ESTADO no mueve la ETAPA: aunque la tarea esté en una
        # etapa plegada, el estado se abre sin cambiarla de etapa.
        self.task.write({"stage_id": self.stage_folded.id, "state": "1_done"})
        self.assertTrue(self.line.is_task_closed)
        self.line.action_open_task()
        self.assertEqual(self.task.state, "01_in_progress")
        self.assertFalse(self.line.is_task_closed)
        self.assertEqual(self.task.stage_id, self.stage_folded)
