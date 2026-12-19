# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
import json
from unittest.mock import patch

from odoo.tests import tagged

from odoo.addons.base.tests.common import HttpCase


@tagged("-at_install", "post_install")
class TestChatterMessages(HttpCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.password = "CRM_Chatter_Test_2026!"
        cls.test_user = cls.env["res.users"].create(
            {
                "name": "Chatter test user",
                "login": "crm_chatter_test_user",
                "password": cls.password,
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
        cls.account_user = cls.env["res.users"].create(
            {
                "name": "Chatter accounting user",
                "login": "crm_chatter_account_user",
                "password": cls.password,
                "company_id": cls.env.company.id,
                "company_ids": [(6, 0, cls.env.company.ids)],
                "groups_id": [
                    (
                        6,
                        0,
                        [
                            cls.env.ref("base.group_user").id,
                            cls.env.ref("account.group_account_user").id,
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
        cls.standalone_opportunity = cls.env["crm.lead"].create(
            {
                "name": "Opportunity without quotations",
                "type": "opportunity",
                "partner_id": cls.partner.id,
            }
        )
        cls.standalone_order = cls.env["sale.order"].create(
            {"partner_id": cls.partner.id}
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
        cls.standalone_opportunity_message = cls.standalone_opportunity.message_post(
            body="Standalone opportunity message",
            subtype_xmlid="mail.mt_note",
        )
        cls.standalone_order_message = cls.standalone_order.message_post(
            body="Standalone order message",
            subtype_xmlid="mail.mt_note",
        )
        cls.partner_message = cls.partner.message_post(
            body="Partner message",
            subtype_xmlid="mail.mt_note",
        )

    def _request_messages(self, model, record):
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

    def _fetch_messages(self, model, record, user=None):
        user = user or self.test_user
        self.authenticate(user.login, self.password)
        return self._request_messages(model, record)

    def _assert_messages_present_once(self, result, expected, excluded=()):
        message_ids = result["messages"]
        expected_ids = [message.id for message in expected]
        excluded_ids = [message.id for message in excluded]
        self.assertTrue(set(expected_ids).issubset(message_ids))
        self.assertFalse(set(excluded_ids) & set(message_ids))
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
        self._assert_messages_present_once(
            result,
            [self.opportunity_message, self.order_message],
            [self.other_message],
        )
        self.assertEqual(self.opportunity_message.model, "crm.lead")
        self.assertEqual(self.order_message.model, "sale.order")

    def test_opportunity_chatter_includes_linked_order_messages(self):
        result = self._fetch_messages("crm.lead", self.opportunity)
        self._assert_messages_present_once(
            result,
            [self.opportunity_message, self.order_message],
            [self.other_message],
        )
        self.assertEqual(self.order_message.model, "sale.order")

    def test_unlinked_records_keep_their_native_chatter(self):
        opportunity_result = self._fetch_messages(
            "crm.lead", self.standalone_opportunity
        )
        order_result = self._fetch_messages("sale.order", self.standalone_order)
        self._assert_messages_present_once(
            opportunity_result, [self.standalone_opportunity_message]
        )
        self._assert_messages_present_once(
            order_result, [self.standalone_order_message]
        )

    def test_non_crm_threads_keep_the_standard_fetch(self):
        result = self._fetch_messages("res.partner", self.partner)
        self._assert_messages_present_once(result, [self.partner_message])

    def test_missing_thread_keeps_the_standard_fetch(self):
        missing_order = self.env["sale.order"].browse(999999999)
        result = self._fetch_messages("sale.order", missing_order)
        self.assertEqual(result["messages"], [])

    def test_order_without_crm_access_does_not_leak_opportunity_messages(self):
        result = self._fetch_messages("sale.order", self.order, self.account_user)
        self._assert_messages_present_once(result, [self.order_message])

    def test_opportunity_without_sale_access_keeps_its_native_messages(self):
        self.authenticate(self.test_user.login, self.password)
        sale_order_model = type(self.env["sale.order"])
        with patch.object(sale_order_model, "has_access", return_value=False):
            result = self._request_messages("crm.lead", self.opportunity)
        self._assert_messages_present_once(result, [self.opportunity_message])
