==============================
CRM Sale Order Shared Chatter
==============================

This addon augments Odoo's existing chatter message fetch for CRM opportunities
and their linked quotations/sales orders. The native chatter component and
composer are unchanged. The same timeline includes the messages of the
opportunity and linked sales documents.

Messages and attachments remain attached to their original records. Nothing
is copied or moved. Odoo's native clickable message-source indicator links a
related message back to its opportunity or quotation/order. Posting from a
form continues to post to the record currently open.

* In a quotation or sales-order chatter, messages from the linked opportunity
  and that document appear together.
* In an opportunity chatter, messages from the opportunity and all accessible
  linked quotations/sales orders appear together.

Security
========

Only related records readable under the current user's access rights and
record rules are included. The addon does not use ``sudo``.
