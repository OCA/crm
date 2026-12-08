from .test_crm_stage_project_task_base import TestCrmStageProjectTaskCommon


class TestProjectTask(TestCrmStageProjectTaskCommon):
    def test_has_closed_states(self):
        """Return False until every task in the recordset is closed."""
        state = self.tasks._has_closed_states()
        self.assertFalse(state, "Open tasks must not count as closed.")

        self.task_1.state = "1_done"
        state = self.tasks._has_closed_states()
        self.assertFalse(state, "One open task must keep the recordset open.")

        self.task_2.state = "1_canceled"
        state = self.tasks._has_closed_states()
        self.assertTrue(state, "Done and canceled tasks must count as closed.")

    def test_subtask_inherits_parent_lead(self):
        """Copy the parent lead onto a subtask, including after parent changes."""
        self.task_1.write(
            {
                "lead_id": self.lead.id,
                "lead_stage_id": self.stage_team1_2.id,
            }
        )
        other_lead = self.env["crm.lead"].create({"name": "Other Lead"})
        subtask = self.env["project.task"].create(
            {
                "name": "Subtask",
                "parent_id": self.task_1.id,
                "lead_id": other_lead.id,
            }
        )
        self.assertEqual(
            subtask.lead_id,
            self.lead,
            "A subtask must take the parent lead.",
        )
        self.assertEqual(
            subtask.lead_stage_id,
            self.stage_team1_2,
            "A subtask must take the parent lead stage.",
        )

        self.task_2.write(
            {
                "lead_id": other_lead.id,
                "lead_stage_id": self.stage_team1_1.id,
            }
        )
        subtask.parent_id = self.task_2
        self.assertEqual(
            subtask.lead_id,
            other_lead,
            "Changing the parent must copy the new parent lead.",
        )
        self.assertEqual(
            subtask.lead_stage_id,
            self.stage_team1_1,
            "Changing the parent must copy the new parent lead stage.",
        )

    def test_explicit_lead_without_parent_lead(self):
        """Keep an explicit lead when the parent task has none."""
        subtask = self.env["project.task"].create(
            {
                "name": "Subtask",
                "parent_id": self.task_1.id,
                "lead_id": self.lead.id,
                "lead_stage_id": self.stage_team1_1.id,
            }
        )
        self.assertEqual(
            subtask.lead_id,
            self.lead,
            "An explicit lead must stay when the parent has no lead.",
        )
        self.assertEqual(
            subtask.lead_stage_id,
            self.stage_team1_1,
            "An explicit lead stage must stay when the parent has no lead.",
        )
