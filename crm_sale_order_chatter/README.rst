==============================
CRM Sale Order Shared Chatter
==============================

This addon makes the chatter of a linked opportunity and the chatters of its
quotations and sales orders accessible from both sides. It reuses the native
Odoo chatter components and the existing ``mail.thread`` records. Messages
and attachments are not copied or duplicated.

Usage
=====

Install this addon together with ``sale_crm``.

* On a quotation or sales order linked to an opportunity, open the
  **Opportunity Conversation** tab to view and post on the opportunity's
  existing chatter.
* On an opportunity, open **Linked Order Conversations** to view the native
  chatter of each linked quotation or sales order.
* The normal chatter of each record remains in place for its own messages,
  activities, and tracking events.

Each conversation remains attached to its original record. A message sent from
the shared opportunity panel is posted once on the opportunity; a message sent
from a linked-order panel is posted once on that order. All quotations and
orders linked to the same opportunity can see the opportunity conversation.

Security
========

The shared panels access linked records using the current user's normal access
rights and record rules. They do not use ``sudo``. Users must be allowed to
read the corresponding opportunity or sales order to use its chatter.
