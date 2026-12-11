# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import json

from odoo.tests import tagged

from odoo.addons.base.tests.common import HttpCase


@tagged("-at_install", "post_install")
class TestChatterMessages(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.test_user = cls.env["res.users"].create(
            {
                "name": "Chatter test user",
                "login": "crm_chatter_test_user",
                "password": "CRM_Chatter_Test_2026!",
                "company_id": cls.env.company.id,
                "company_ids": [(6, 0, cls.env.company.ids)],
                "groups_id": [
                    (
                        6,
                        0,
                        [
                            cls.env.ref("base.group_user").id,
                            cls.env.ref("base.group_system").id,
                            cls.env.ref("sales_team.group_sale_manager").id,
                        ],
                    )
                ],
            }
        )
        cls.partner = cls.env["res.partner"].create({"name": "Chatter test partner"})
        cls.opportunity = cls.env["crm.lead"].create(
            {
                "name": "Chatter test opportunity",
                "type": "opportunity",
                "partner_id": cls.partner.id,
            }
        )
        cls.order = cls.env["sale.order"].create(
            {
                "partner_id": cls.partner.id,
                "opportunity_id": cls.opportunity.id,
            }
        )
        cls.other_opportunity = cls.env["crm.lead"].create(
            {
                "name": "Unrelated chatter test opportunity",
                "type": "opportunity",
                "partner_id": cls.partner.id,
            }
        )
        cls.other_order = cls.env["sale.order"].create(
            {
                "partner_id": cls.partner.id,
                "opportunity_id": cls.other_opportunity.id,
            }
        )
        cls.opportunity_message = cls.opportunity.message_post(
            body="Opportunity-only message",
            subtype_xmlid="mail.mt_note",
            attachments=[("opportunity.txt", b"opportunity attachment")],
        )
        cls.order_message = cls.order.message_post(
            body="Order-only message",
            subtype_xmlid="mail.mt_note",
            attachments=[("order.txt", b"order attachment")],
        )
        cls.other_message = cls.other_order.message_post(
            body="Unrelated order message",
            subtype_xmlid="mail.mt_note",
        )

    def _fetch_messages(self, model, record):
        self.authenticate(self.test_user.login, "CRM_Chatter_Test_2026!")
        response = self.url_open(
            "/mail/thread/messages",
            data=json.dumps(
                {
                    "params": {
                        "thread_model": model,
                        "thread_id": record.id,
                        "limit": 100,
                    }
                }
            ),
            headers={"Content-Type": "application/json"},
        )
        self.assertEqual(response.status_code, 200)
        return response.json()["result"]

    def _assert_related_messages(self, result, expected, excluded):
        message_ids = result["messages"]
        expected_ids = [message.id for message in expected]
        self.assertTrue(set(expected_ids).issubset(message_ids))
        self.assertNotIn(excluded, message_ids)
        self.assertEqual(len(message_ids), len(set(message_ids)))
        stored_messages = {
            message["id"]: message for message in result["data"]["mail.message"]
        }
        for message in expected:
            self.assertIn(message.id, stored_messages)
            self.assertEqual(
                stored_messages[message.id]["attachment_ids"],
                message.attachment_ids.ids,
            )

    def test_sale_order_chatter_includes_opportunity_messages(self):
        result = self._fetch_messages("sale.order", self.order)
        self._assert_related_messages(
            result,
            [self.opportunity_message, self.order_message],
            self.other_message.id,
        )
        self.assertEqual(self.opportunity_message.model, "crm.lead")
        self.assertEqual(self.order_message.model, "sale.order")

    def test_opportunity_chatter_includes_linked_order_messages(self):
        result = self._fetch_messages("crm.lead", self.opportunity)
        self._assert_related_messages(
            result,
            [self.opportunity_message, self.order_message],
            self.other_message.id,
        )
        self.assertEqual(self.order_message.model, "sale.order")
