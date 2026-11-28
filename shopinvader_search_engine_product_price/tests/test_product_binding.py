# Copyright 2023 ACSONE SA/NV
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl).

from odoo import Command

from odoo.addons.shopinvader_search_engine.tests.common import TestBindingIndexBase


class TestProductBinding(TestBindingIndexBase):
    def setup_records(self, backend=None):
        rv = super().setup_records(backend=backend)
        self.index = self.env["se.index"].create(
            {
                "name": "product",
                "backend_id": self.backend.id,
                "model_id": self.env.ref("product.model_product_product").id,
                "serializer_type": "shopinvader_product_exports",
            }
        )
        # Demo data is not loaded in tests: same pricelist as the one of
        # product_get_price_helper and a product with the price of the old demo one
        self.pricelist = self.env["product.pricelist"].create(
            {
                "name": "Business Pricelist",
                "currency_id": self.env.ref("base.USD").id,
                "item_ids": [
                    Command.create(
                        {
                            "base": "list_price",
                            "compute_price": "percentage",
                            "percent_price": 20,
                        }
                    )
                ],
            }
        )
        self.product = self.env["product.product"].create(
            {"name": "Customizable Desk", "list_price": 750.0}
        )
        self.product_binding = self.product._add_to_index(self.index)
        return rv

    def test_binding_price(self):
        self.product_binding.recompute_json()
        data = self.product_binding.data
        self.assertEqual(
            data["price"],
            {
                "value": 750.0,
                "tax_included": False,
                "discount": 0.0,
                "original_value": 750.0,
            },
        )

    def test_binding_price_pricelist(self):
        self.index.backend_id.pricelist_id = self.pricelist
        self.product_binding.recompute_json()
        data = self.product_binding.data
        self.assertEqual(
            data["price"],
            {
                "value": 600.0,
                "tax_included": False,
                "discount": 0.0,
                "original_value": 600.0,
            },
        )
