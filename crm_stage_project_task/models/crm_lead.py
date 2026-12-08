import logging

from odoo import _, fields, models
from odoo.exceptions import UserError

_logger = logging.getLogger(__name__)


class CRMLead(models.Model):
    _inherit = "crm.lead"

    task_ids = fields.One2many("project.task", "lead_id")

    def _can_change_stage(self) -> bool:
        """Return whether every lead may leave its current stage.

        Open tasks of the current stage block the move, including tasks the
        current user cannot read. Tasks of another stage do not.

        Returns:
            bool: True when the stage can change, False otherwise.
        """
        for record in self:
            stage = record.stage_id
            stage_tasks = record.sudo().task_ids.filtered(
                lambda task, stage=stage: task.lead_stage_id == stage
            )
            if (
                record.stage_id.check_task_state
                and not stage_tasks._has_closed_states()
            ):
                return False
        return True

    def _create_tasks_by_template(self):
        """Create missing tasks from the current stage templates.

        Templates already used on the lead are read with sudo, so tasks hidden
        by record rules are not created again.

        Returns:
            None
        """
        for record in self:
            existing_templates = record.sudo().task_ids.crm_task_template_id
            template_to_create = record.stage_id.task_template_ids - existing_templates
            if not template_to_create:
                continue
            tasks = template_to_create.create_crm_tasks(record)
            _logger.info(
                f"Tasks #ID {tasks.ids} were created for CRM lead #ID {record.id}"
            )

    def write(self, vals):
        stage_id = vals.get("stage_id")
        if stage_id:
            # Checking the possibility of changing stage_id
            state = self._can_change_stage()
            if not state:
                raise UserError(
                    _(
                        "Changing the stage is not possible "
                        "because the tasks have not been completed!"
                    )
                )
        result = super().write(vals)
        if stage_id:
            # Creating tasks based on stage
            self._create_tasks_by_template()
        return result
