from odoo import api, fields, models

from odoo.addons.project.models.project_task import CLOSED_STATES


class ProjectTask(models.Model):
    _inherit = "project.task"

    lead_id = fields.Many2one(
        "crm.lead",
        compute="_compute_lead_id",
        store=True,
        readonly=False,
        recursive=True,
    )
    lead_stage_id = fields.Many2one(
        "crm.stage",
        compute="_compute_lead_id",
        store=True,
        readonly=False,
        recursive=True,
    )
    crm_task_template_id = fields.Many2one("crm.task.template")

    def _has_closed_states(self) -> bool:
        """
        Has all task closed states

        Returns:
            bool: If all tasks have a closed state,
                returns True, otherwise returns False.
        """
        for record in self:
            if record.state not in CLOSED_STATES:
                return False
        return True

    @api.model_create_multi
    def create(self, vals_list):
        """Apply the parent lead on create when the parent is linked to one.

        Stored computed fields keep an explicit create value, so the parent
        lead must be forced into vals before insert.

        Args:
            vals_list (list): Create values for new tasks.

        Returns:
            project.task: Created tasks.
        """
        for vals in vals_list:
            parent = self.browse(vals.get("parent_id"))
            if parent.lead_id:
                vals["lead_id"] = parent.lead_id.id
                vals["lead_stage_id"] = parent.lead_stage_id.id
        return super().create(vals_list)

    @api.depends("parent_id", "parent_id.lead_id", "parent_id.lead_stage_id")
    def _compute_lead_id(self):
        """Copy the parent CRM lead when the parent is linked to one.

        An explicit lead is kept when the parent has no lead. Changing the
        parent later updates the lead the same way.

        Returns:
            None
        """
        for task in self:
            parent = task.parent_id
            if parent.lead_id:
                task.lead_id = parent.lead_id
                task.lead_stage_id = parent.lead_stage_id
            else:
                task.lead_id = task.lead_id
                task.lead_stage_id = task.lead_stage_id
