# Copyright 2017-2024 ForgeFlow S.L. (https://www.forgeflow.com)
# License LGPL-3.0 or later (https://www.gnu.org/licenses/lgpl.html)
from uuid import uuid4

from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestCrmLeadLine(TransactionCase):
    def setUp(self):
        super().setUp()
        self.product_obj = self.env["product.product"]
        self.lead_line_obj = self.env["crm.lead.line"]
        self.partner = self.env["res.partner"].create(
            {
                "name": "Test partner 1",
                "street": "Test street 1",
                "city": "Test city 1",
            }
        )
        self.partner_2 = self.env["res.partner"].create(
            {
                "name": "Test partner 2",
                "street": "Test street 2",
                "city": "Test city 2",
            }
        )
        self.team = self.env["crm.team"].create(
            {
                "name": "Test team",
            }
        )
        self.lead = self.env["crm.lead"].create(
            {
                "type": "lead",
                "name": "Test lead new",
                "partner_id": self.partner.id,
                "description": "This is the description of the test new lead.",
                "team_id": self.team.id,
            }
        )

        # Categories
        self.category_1 = self.create_category()
        self.category_2 = self.create_category()
        self.category_3 = self.create_category()

        # Products
        self.product_1 = self.product_obj.create(
            {
                "name": "Product 1",
                "categ_id": self.category_1.id,
                "list_price": 142.0,
            }
        )
        self.product_2 = self.product_obj.create(
            {
                "name": "Product 2",
                "categ_id": self.category_2.id,
                "list_price": 1420.0,
            }
        )
        self.product_3 = self.product_obj.create(
            {
                "name": "Product 3",
                "categ_id": self.category_3.id,
                "list_price": 14200.0,
            }
        )

    @classmethod
    def create_category(cls, name=None, parent=None, **kwargs):
        """
        Create a category using a default set of values. Those values can be overridden
        by passing keyword arguments.
        :param name: Name of the category
        :type name: str
        :return: product.category
        :rtype: product.category
        """
        if name is None:
            name = "CATEGORY"
        else:
            name = f"{name} - {str(uuid4())[:8]}"

        if parent is None:
            parent = cls.env["product.category"].search(
                [["parent_id", "=", False]], limit=1
            )
            if not parent:
                parent = cls.env["product.category"].create(
                    {"name": f"{str(uuid4())[:8]}"}
                )

        values = {
            "name": name,
            "parent_id": parent.id,
        }

        # If the user has provided values, then update the default values
        values.update(**kwargs)

        return cls.env["product.category"].create(values)

    def test_01_lead_lines(self):
        """Tests for Crm Lead Line"""
        # Create new lead line with product id
        self.lead_line_1 = self.lead_line_obj.create(
            {
                "lead_id": self.lead.id,
                "name": self.product_1.name,
                "product_id": self.product_1.id,
                "uom_id": self.product_1.uom_id.id,
                "price_unit": self.product_1.list_price,
            }
        )
        # Create new lead line with category id
        self.lead_line_2 = self.lead_line_obj.create(
            {
                "lead_id": self.lead.id,
                "name": self.product_2.categ_id.name,
                "category_id": self.product_2.categ_id.id,
            }
        )
        # Create new lead line with product template
        self.lead_line_3 = self.lead_line_obj.create(
            {
                "lead_id": self.lead.id,
                "name": self.product_3.product_tmpl_id.name,
                "product_tmpl_id": self.product_3.product_tmpl_id.id,
            }
        )

        self.lead_line_1._onchange_product_id()
        self.lead_line_2._onchange_category_id()
        self.lead_line_2._onchange_uom_id()
        self.lead_line_3._onchange_product_tmpl_id()
        self.lead_line_3._onchange_product_id()

        # Check values have been introduced correctly
        self.assertEqual(
            self.lead_line_1.category_id,
            self.product_1.categ_id,
            "Lead line category should be equal to product 1category",
        )
        self.assertEqual(
            self.lead_line_1.product_tmpl_id,
            self.product_1.product_tmpl_id,
            "Lead line product template should be equal to product 1 template",
        )
        self.assertEqual(
            self.lead_line_3.category_id,
            self.product_3.categ_id,
            "Lead line category should be equal to product 3category",
        )

        lead_line_4 = self.lead_line_obj.create(
            {
                "lead_id": self.lead.id,
                "name": self.product_1.name,
                "product_id": self.product_1.id,
            }
        )
        lead_line_4._onchange_product_id()

        # Change category and check that product and template are now None
        lead_line_4.write({"category_id": self.product_2.categ_id.id})
        lead_line_4._onchange_category_id()
        self.assertNotEqual(
            lead_line_4.product_id,
            self.product_1,
            "Lead line product should be equal to None",
        )
        self.assertNotEqual(
            lead_line_4.product_tmpl_id,
            self.product_1.product_tmpl_id,
            "Lead line product template should be equal to None",
        )

    def test_02_lead_to_opportunity(self):
        # Write one lead line to CRM Lead
        self.lead.write(
            {
                "lead_line_ids": [
                    (
                        0,
                        0,
                        {
                            "lead_id": self.lead.id,
                            "name": self.product_3.name,
                            "product_id": self.product_3.id,
                            "category_id": self.product_3.categ_id.id,
                            "price_unit": self.product_3.list_price,
                        },
                    )
                ]
            }
        )
        self.lead._onchange_lead_line_ids()

        # Check if planned revenue is correctly set for lead line 1
        self.assertEqual(
            self.lead.lead_line_ids[0].expected_revenue,
            self.product_3.list_price,
            "Planned revenue should be equal to the product standard price",
        )

        self.lead.convert_opportunity(self.partner_2)

        lead_line_1 = self.lead.lead_line_ids[0]

        self.assertEqual(
            lead_line_1.prorated_revenue,
            round(lead_line_1.expected_revenue * self.lead.probability * (1 / 100), 2),
            "Expected revenue should be planned revenue times the probability",
        )

        self.lead.write({"probability": 30})

        self.assertEqual(
            lead_line_1.prorated_revenue,
            round(lead_line_1.expected_revenue * self.lead.probability * (1 / 100), 5),
            "Expected revenue should be planned revenue times the probability",
        )

    def test_03_product_change_resets_uom_not_allowed(self):
        product = self.product_obj.create(
            {
                "name": "Product sold in hours",
                "uom_id": self.env.ref("uom.product_uom_hour").id,
                "list_price": 30.0,
            }
        )
        lead_line = self.lead_line_obj.create(
            {
                "lead_id": self.lead.id,
                "name": product.name,
                "product_id": product.id,
                "uom_id": self.env.ref("uom.product_uom_unit").id,
            }
        )
        lead_line._onchange_product_id()
        self.assertEqual(lead_line.uom_id, product.uom_id)
        self.assertEqual(lead_line.price_unit, 30.0)

    def test_04_product_change_keeps_allowed_uom(self):
        dozen = self.env.ref("uom.product_uom_dozen")
        dozen.active = True
        self.product_1.uom_ids = dozen
        lead_line = self.lead_line_obj.create(
            {
                "lead_id": self.lead.id,
                "name": self.product_1.name,
                "product_id": self.product_1.id,
                "uom_id": dozen.id,
            }
        )
        lead_line._onchange_product_id()
        self.assertEqual(lead_line.uom_id, dozen)
        self.assertEqual(lead_line.price_unit, 12 * self.product_1.list_price)
