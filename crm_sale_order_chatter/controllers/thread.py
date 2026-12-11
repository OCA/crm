# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import http
from odoo.exceptions import AccessError
from odoo.http import request
from odoo.osv import expression

from odoo.addons.mail.controllers.thread import ThreadController as MailThreadController
from odoo.addons.mail.tools.discuss import Store


class ThreadController(MailThreadController):
    @http.route()
    def mail_thread_messages(
        self,
        thread_model,
        thread_id,
        search_term=None,
        before=None,
        after=None,
        around=None,
        limit=30,
    ):
        if thread_model not in ("crm.lead", "sale.order"):
            return super().mail_thread_messages(
                thread_model,
                thread_id,
                search_term=search_term,
                before=before,
                after=after,
                around=around,
                limit=limit,
            )
        try:
            thread_id = int(thread_id)
        except (TypeError, ValueError):
            return super().mail_thread_messages(
                thread_model,
                thread_id,
                search_term=search_term,
                before=before,
                after=after,
                around=around,
                limit=limit,
            )
        thread = request.env[thread_model].browse(thread_id).exists()
        if not thread:
            return super().mail_thread_messages(
                thread_model,
                thread_id,
                search_term=search_term,
                before=before,
                after=after,
                around=around,
                limit=limit,
            )
        thread.check_access("read")
        thread_keys = [(thread_model, thread.id)]
        if thread_model == "crm.lead":
            try:
                orders = request.env["sale.order"].search(
                    [("opportunity_id", "=", thread.id)]
                )
            except AccessError:
                orders = request.env["sale.order"]
            thread_keys.extend(("sale.order", order.id) for order in orders)
        elif thread.opportunity_id:
            try:
                opportunity = request.env["crm.lead"].search(
                    [("id", "=", thread.opportunity_id.id)], limit=1
                )
            except AccessError:
                opportunity = request.env["crm.lead"]
            if opportunity:
                thread_keys.append(("crm.lead", opportunity.id))
        if len(thread_keys) == 1:
            return super().mail_thread_messages(
                thread_model,
                thread_id,
                search_term=search_term,
                before=before,
                after=after,
                around=around,
                limit=limit,
            )
        domain = expression.AND(
            [
                [("message_type", "!=", "user_notification")],
                expression.OR(
                    [
                        [("model", "=", model), ("res_id", "=", record_id)]
                        for model, record_id in thread_keys
                    ]
                ),
            ]
        )
        result = request.env["mail.message"]._message_fetch(
            domain,
            search_term=search_term,
            before=before,
            after=after,
            around=around,
            limit=limit,
        )
        messages = result.pop("messages")
        if not request.env.user._is_public():
            messages.set_message_done()
        return {
            **result,
            "data": Store(messages, for_current_user=True).get_result(),
            "messages": Store.many_ids(messages),
        }
