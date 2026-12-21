# Copyright 2021 Sygel - Valentin Vinagre
# Copyright 2021 Sygel - Manuel Regidor
# Copyright 2024 Tecnativa - Víctor Martínez
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl.html)
from datetime import timedelta

from odoo import Command, exceptions, fields
from odoo.tests import Form, new_test_user
from odoo.tools import mute_logger

from odoo.addons.base.tests.common import BaseCommon


class TestCrmSalespersonPlannerVisitTemplate(BaseCommon):
    _test_user_groups = ("sales_team.group_sale_manager", "base.group_partner_manager")

    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.visit_template_model = cls.env["crm.salesperson.planner.visit.template"]
        cls.partner_model = cls.env["res.partner"]
        cls.close_reason_mode = cls.env["crm.salesperson.planner.visit.close.reason"]
        cls.partner1 = cls.partner_model.create(
            {
                "name": "Partner Visit 1",
                "email": "partner.visit.1@example.com",
                "phone": "1234567890",
            }
        )
        cls.visit_template_base = cls.visit_template_model.create(
            {
                "partner_ids": [Command.set(cls.partner1.ids)],
                "start_date": fields.Date.today(),
                "stop_date": fields.Date.today(),
                "start": fields.Date.today(),
                "stop": fields.Date.today(),
            }
        )
        cls.close_reason = cls.close_reason_mode.create(
            {"name": "close reason", "close_type": "cancel"}
        )

    def test_01_repeat_days(self):
        self.visit_template_base.write(
            {
                "auto_validate": False,
                "interval": 1,
                "rrule_type": "daily",
                "end_type": "count",
                "count": 10,
            }
        )
        self.visit_template_base.action_validate()
        self.visit_template_base.create_visits(days=4)
        self.assertEqual(len(self.visit_template_base.visit_ids), 4)
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.state == "draft"
                )
            ),
            4,
        )
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.calendar_event_id.id
                )
            ),
            0,
        )
        self.assertEqual(self.visit_template_base.state, "in-progress")
        self.visit_template_base.create_visits(days=10)
        self.assertEqual(len(self.visit_template_base.visit_ids), 10)
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.state == "draft"
                )
            ),
            10,
        )
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.calendar_event_id.id
                )
            ),
            0,
        )
        self.assertEqual(self.visit_template_base.state, "done")

    def test_02_repeat_days_autovalidate(self):
        self.visit_template_base.write(
            {
                "auto_validate": True,
                "interval": 1,
                "rrule_type": "daily",
                "end_type": "count",
                "count": 10,
            }
        )
        self.visit_template_base.action_validate()
        self.visit_template_base.create_visits(days=4)
        self.assertEqual(len(self.visit_template_base.visit_ids), 4)
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.state == "draft"
                )
            ),
            0,
        )
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.calendar_event_id.id
                )
            ),
            4,
        )
        self.assertEqual(self.visit_template_base.state, "in-progress")
        self.visit_template_base.create_visits(days=10)
        self.assertEqual(len(self.visit_template_base.visit_ids), 10)
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.state == "draft"
                )
            ),
            0,
        )
        self.assertEqual(
            len(
                self.visit_template_base.visit_ids.filtered(
                    lambda a: a.calendar_event_id.id
                )
            ),
            10,
        )
        self.assertEqual(self.visit_template_base.state, "done")

    def test_03_change_visit_date(self):
        visit_template = self.visit_template_base.copy()
        visit_template.write(
            {
                "auto_validate": True,
                "interval": 1,
                "rrule_type": "daily",
                "end_type": "count",
                "count": 10,
            }
        )
        visit_template.create_visits(days=10)
        visit_0 = visit_template.visit_ids[:1]
        event_id_0 = visit_0.calendar_event_id
        self.assertEqual(visit_0.date, event_id_0.start_date)
        visit_0.write({"date": fields.Date.today() + timedelta(days=7)})
        self.assertEqual(event_id_0.start_date, fields.Date.today() + timedelta(days=7))
        event_id_0.write(
            {
                "start": fields.Datetime.today() + timedelta(days=14),
                "stop": fields.Datetime.today() + timedelta(days=14),
            }
        )
        self.assertEqual(visit_0.date, fields.Date.today() + timedelta(days=14))

    @mute_logger("odoo.models.unlink")
    def test_04_cancel_visit(self):
        visit_template = self.visit_template_base.copy()
        visit_template.write(
            {
                "auto_validate": True,
                "interval": 1,
                "rrule_type": "daily",
                "end_type": "count",
                "count": 10,
            }
        )
        visit_template.create_visits(days=10)
        first_visit = visit_template.visit_ids[:1]
        self.assertTrue(first_visit.calendar_event_id)
        with self.assertRaises(exceptions.ValidationError):
            first_visit.unlink()
        self.assertEqual(len(visit_template.visit_ids), 10)
        first_visit.action_cancel(self.close_reason)
        self.assertFalse(first_visit.calendar_event_id)
        first_visit.unlink()
        self.assertEqual(len(visit_template.visit_ids), 9)

    def test_05_repeat_weeks(self):
        self.visit_template_base.write(
            {
                "start_date": fields.Date.today(),
                "interval": 1,
                "rrule_type": "weekly",
                "tue": True,
                "end_type": "end_date",
                "until": fields.Date.today() + timedelta(days=90),
            }
        )

        dates = [
            self.visit_template_base.start_date + timedelta(days=i) for i in range(91)
        ]
        filtered_tue_dates = [d for d in dates if d.weekday() == 1]

        self.visit_template_base.action_validate()
        self.assertFalse(self.visit_template_base.visit_ids)
        create_model = self.env["crm.salesperson.planner.visit.template.create"]
        create_item = create_model.with_context(
            active_id=self.visit_template_base.id
        ).create({"date_to": filtered_tue_dates[2]})
        create_item.create_visits()
        self.assertEqual(self.visit_template_base.state, "done")
        visit_dates = self.visit_template_base.visit_ids.mapped("date")
        self.assertIn(fields.Date.to_date(filtered_tue_dates[4]), visit_dates)
        self.assertEqual(
            self.visit_template_base.last_visit_date,
            fields.Date.to_date(filtered_tue_dates[len(filtered_tue_dates) - 1]),
        )

    def test_06_repeat_months_count_01(self):
        self.visit_template_base.write(
            {
                "start_date": "2024-03-08",
                "interval": 1,
                "rrule_type": "monthly",
                "end_type": "count",
                "count": 2,
                "month_by": "date",
                "day": 1,
            }
        )
        self.visit_template_base.action_validate()
        self.assertFalse(self.visit_template_base.visit_ids)
        create_model = self.env["crm.salesperson.planner.visit.template.create"]
        create_item = create_model.with_context(
            active_id=self.visit_template_base.id
        ).create(
            {"date_to": (fields.Date.today() + timedelta(days=2)).strftime("%Y-%m-%d")}
        )
        create_item.create_visits()
        self.assertEqual(self.visit_template_base.state, "done")
        self.assertEqual(len(self.visit_template_base.visit_ids), 2)
        visit_dates = self.visit_template_base.visit_ids.mapped("date")
        self.assertIn(fields.Date.to_date("2024-04-01"), visit_dates)
        self.assertEqual(
            self.visit_template_base.last_visit_date,
            fields.Date.to_date("2024-05-01"),
        )

    def test_06_repeat_months_count_02(self):
        self.visit_template_base.write(
            {
                "start_date": "2024-03-08",
                "interval": 1,
                "rrule_type": "monthly",
                "end_type": "count",
                "count": 2,
                "month_by": "day",
                "byday": "1",
                "weekday": "MON",
            }
        )
        self.visit_template_base.action_validate()
        self.assertFalse(self.visit_template_base.visit_ids)
        create_model = self.env["crm.salesperson.planner.visit.template.create"]
        create_item = create_model.with_context(
            active_id=self.visit_template_base.id
        ).create(
            {"date_to": (fields.Date.today() + timedelta(days=2)).strftime("%Y-%m-%d")}
        )
        create_item.create_visits()
        self.assertEqual(self.visit_template_base.state, "done")
        self.assertEqual(len(self.visit_template_base.visit_ids), 2)
        visit_dates = self.visit_template_base.visit_ids.mapped("date")
        self.assertIn(fields.Date.to_date("2024-04-01"), visit_dates)
        self.assertEqual(
            self.visit_template_base.last_visit_date,
            fields.Date.to_date("2024-05-06"),
        )

    def test_07_repeat_yearly_count_01(self):
        self.visit_template_base.write(
            {
                "start_date": "2024-03-08",
                "interval": 1,
                "rrule_type": "yearly",
                "end_type": "count",
                "count": 2,
            }
        )
        self.visit_template_base.action_validate()
        self.assertFalse(self.visit_template_base.visit_ids)
        create_model = self.env["crm.salesperson.planner.visit.template.create"]
        create_item = create_model.with_context(
            active_id=self.visit_template_base.id
        ).create(
            {"date_to": (fields.Date.today() + timedelta(days=2)).strftime("%Y-%m-%d")}
        )
        create_item.create_visits()
        self.assertEqual(self.visit_template_base.state, "done")
        self.assertEqual(len(self.visit_template_base.visit_ids), 2)
        visit_dates = self.visit_template_base.visit_ids.mapped("date")
        self.assertIn(fields.Date.to_date("2024-03-08"), visit_dates)
        self.assertEqual(
            self.visit_template_base.last_visit_date,
            fields.Date.to_date("2025-03-08"),
        )

    def test_08_create_allday_template(self):
        with Form(self.visit_template_model) as template_form:
            template_form.partner_ids.add(self.partner1)
            template_form.start_date = fields.Date.today()
            template_form.end_type = "count"
            template_form.count = 1
        visit_template = template_form.record
        self.assertTrue(visit_template.allday)

    def test_09_multi_company(self):
        other_company = self.env["res.company"].sudo().create({"name": "Other company"})
        vals = {
            "partner_ids": [Command.set(self.partner1.ids)],
            "start_date": fields.Date.today(),
            "stop_date": fields.Date.today(),
            "start": fields.Date.today(),
            "stop": fields.Date.today(),
            "user_id": False,
        }
        own_template, other_template = self.visit_template_model.sudo().create(
            [vals, dict(vals, company_id=other_company.id)]
        )
        salesman = new_test_user(
            self.env,
            login="planner_template_salesman",
            groups="sales_team.group_sale_salesman",
        )
        self.assertEqual(
            self.visit_template_model.with_user(salesman).search(
                [("id", "in", (own_template | other_template).ids)]
            ),
            own_template,
        )

    def test_10_not_allday_template(self):
        now = fields.Datetime.now().replace(microsecond=0)
        visit_template = self.visit_template_model.create(
            {
                "partner_ids": [Command.set(self.partner1.ids)],
                "allday": False,
                "start": now,
                "stop": now + timedelta(hours=1),
            }
        )
        self.assertFalse(visit_template.start_date)
        self.assertFalse(visit_template.stop_date)

    def test_11_onchange_end_type(self):
        with Form(self.visit_template_base) as template_form:
            template_form.end_type = "count"
            template_form.count = 3
            template_form.end_type = "end_date"
            self.assertEqual(template_form.count, 0)
            template_form.until = fields.Date.today() + timedelta(days=3)
            template_form.end_type = "forever"
            self.assertEqual(template_form.count, 0)
            self.assertFalse(template_form.until)

    def test_12_cron_create_visits(self):
        self.visit_template_base.write(
            {
                "auto_validate": False,
                "interval": 1,
                "rrule_type": "daily",
                "end_type": "count",
                "count": 3,
            }
        )
        self.visit_template_base.action_validate()
        self.visit_template_model._cron_create_visits()
        self.assertEqual(len(self.visit_template_base.visit_ids), 3)
        self.assertEqual(self.visit_template_base.state, "done")
