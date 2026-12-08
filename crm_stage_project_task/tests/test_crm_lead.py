from odoo.exceptions import UserError

from .test_crm_stage_project_task_base import TestCrmStageProjectTaskCommon


class TestCrmLeadFlow(TestCrmStageProjectTaskCommon):
    def test_can_change_stage(self):
        """
        Test flow where check the possibility
        to change stage for crm lead.
        """
        # Create a new lead

        self.assertFalse(self.lead.task_ids, "Lead tasks must be empty")

        self.lead.stage_id = self.stage_team1_2

        # Lead with unclosed tasks
        result = self.lead._can_change_stage()
        self.assertFalse(result, "Result must be False")

        # Disable check task state for crm lead
        self.stage_team1_2.check_task_state = False
        result = self.lead._can_change_stage()
        self.assertTrue(result, "Result must be True")

        # Set "Done" for all crm tasks
        self.stage_team1_2.check_task_state = True
        self.lead.task_ids.write({"state": "1_done"})
        result = self.lead._can_change_stage()
        self.assertTrue(result, "Result must be True")

        # Empty crm lead record
        result = self.env["crm.lead"]._can_change_stage()
        self.assertTrue(result, "Result must be True")

    def test_can_change_stage_ignores_other_stage_tasks(self):
        """Ignore open tasks that belong to another stage."""
        self.lead.stage_id = self.stage_team1_2
        self.env["project.task"].create(
            {
                "name": "Other stage task",
                "lead_id": self.lead.id,
                "lead_stage_id": self.stage_team1_1.id,
            }
        )
        self.lead.task_ids.filtered(
            lambda task: task.lead_stage_id == self.lead.stage_id
        ).write({"state": "1_done"})
        self.assertTrue(
            self.lead._can_change_stage(),
            "Open tasks from another stage must not block the move.",
        )

    def test_create_task_by_template01(self):
        """Create stage tasks on the company default project."""
        self.lead.stage_id = self.stage_team1_2
        self.assertEqual(
            [(task.name, task.project_id) for task in self.lead.task_ids],
            [
                ("Test Task #1", self.project_pigs),
                ("Test Task #2", self.project_pigs),
            ],
            "Both templates must create a task on the default project.",
        )

    def test_create_tasks_by_template02(self):
        """Create stage tasks without a project when none is configured."""
        self.env.company.stage_project_id = False
        self.lead.stage_id = self.stage_team1_2
        self.assertEqual(
            [(task.name, task.project_id) for task in self.lead.task_ids],
            [
                ("Test Task #1", self.env["project.project"]),
                ("Test Task #2", self.env["project.project"]),
            ],
            "Both templates must create a task with an empty project.",
        )

    def test_crm_lead_flow(self):
        """Block the next stage until the current stage tasks are closed."""
        self.lead.stage_id = self.stage_team1_2
        self.assertEqual(
            [(task.name, task.project_id) for task in self.lead.task_ids],
            [
                ("Test Task #1", self.project_pigs),
                ("Test Task #2", self.project_pigs),
            ],
            "Entering the stage must create both template tasks.",
        )
        with self.assertRaises(
            UserError,
            msg="Open stage tasks must block the next stage.",
        ):
            self.lead.stage_id = self.stage_team1_won
        self.lead.task_ids.write({"state": "1_done"})
        self.lead.stage_id = self.stage_team1_won
        self.assertEqual(
            self.lead.stage_id,
            self.stage_team1_won,
            "The lead must move after its stage tasks are closed.",
        )
