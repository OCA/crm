# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "CRM Sale Order Shared Chatter",
    "summary": "Include linked opportunity and order messages in the same chatter",
    "version": "18.0.1.0.0",
    "category": "Sales/CRM",
    "website": "https://github.com/OCA/crm",
    "author": "Semper-Connect, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": ["sale_crm"],
    "data": ["data/cleanup_previous_chatter_tabs.xml"],
}
