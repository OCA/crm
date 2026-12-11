==============================
CRM Sale Order Shared Chatter
==============================

This addon extends Odoo's existing chatter message fetch for CRM opportunities
and their linked quotations/sales orders. The native chatter component and
composer remain unchanged; the same timeline includes the messages of the
opportunity and linked sales documents.

Business context
================

An incoming request to a sales mailbox may create an opportunity. Sales staff
then read that full conversation to prepare one or more quotations (often one
or two). Keeping the opportunity exchanges visible in the quotation's native
chatter preserves the context used to build the offer and avoids switching
between separate chatter panels.

Messages and attachments stay attached to their original records. Nothing is
copied or moved. Odoo's native clickable message-source indicator links a
related message back to its opportunity or quotation/order. Posting from a
form continues to post to the record currently open.

* In a quotation or sales-order chatter, messages from the linked opportunity
  and that document appear together.
* In an opportunity chatter, messages from the opportunity and all accessible
  linked quotations/sales orders appear together.

The addon does not configure incoming email aliases; it only displays messages
already routed to the opportunity or sale order.

Compatibility
=============

Compatible with Odoo 18.0 Community and Enterprise. The addon depends on
``sale_crm`` and uses the standard ``mail.thread`` chatter API; it does not
require Enterprise-only models or services.

Security
========

Only related records readable under the current user's access rights and
record rules are included. The addon does not use ``sudo``.
