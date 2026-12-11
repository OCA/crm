# Copyright 2026 Semper-Connect
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "CRM Sale Order Shared Chatter",
    "summary": "Display related opportunity and order chatters without duplication",
    "version": "18.0.1.0.0",
    "category": "Sales/CRM",
    "website": "https://github.com/OCA/crm",
    "author": "Semper-Connect, Odoo Community Association (OCA)",
    "license": "AGPL-3",
    "application": False,
    "installable": True,
    "depends": ["sale_crm"],
    "data": [
        "views/crm_lead_views.xml",
        "views/sale_order_views.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "crm_sale_order_chatter/static/src/js/opportunity_chatter_field.esm.js",
            "crm_sale_order_chatter/static/src/xml/opportunity_chatter_field.xml",
            "crm_sale_order_chatter/static/src/scss/opportunity_chatter_field.scss",
        ],
    },
}
