# Copyright 2025 Moduon Team S.L.
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl-3.0)

from odoo.tests import Form

from odoo.addons.base.tests.common import BaseCommon


class TestCRMDateDeadlineRequired(BaseCommon):
    _test_user_groups = ("sales_team.group_sale_salesman",)

    def _check_required(self, view=None):
        lead_model = self.env["crm.lead"]
        # Check required in opportunity
        opportunity_form = Form(
            lead_model.with_context(default_type="opportunity"), view=view
        )
        opportunity_form.name = "Test Opportunity"
        with self.assertRaises(AssertionError):
            opportunity_form.save()
        opportunity_form.date_deadline = "2025-01-01"
        opportunity_form.save()
        # Check not required in lead
        lead_form = Form(lead_model.with_context(default_type="lead"), view=view)
        lead_form.name = "Test Lead"
        lead_form.save()

    def test_crm_date_deadline_required(self):
        """Check date_deadline required in opportunity form"""
        self._check_required()

    def test_crm_date_deadline_required_quick_create(self):
        """Check date_deadline required in opportunity quick create form"""
        self._check_required(view="crm.quick_create_opportunity_form")
