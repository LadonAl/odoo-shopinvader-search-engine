# Copyright 2023 ACSONE SA/NV
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command

from odoo.addons.connector_search_engine.tests.common import (
    TestSeBackendCaseBase,
    load_fake_models,
)
from odoo.addons.extendable.tests.common import ExtendableMixin


class TestBindingIndexBase(TestSeBackendCaseBase, ExtendableMixin):
    def setUp(self):
        super().setUp()
        # Load fake models ->/
        from odoo.addons.connector_search_engine.tests.models import (
            FakeSeAdapter,
            SeBackend,
            SeIndex,
        )

        load_fake_models(self, SeIndex, SeBackend)
        # Loading models re-runs the registry hooks, which rebuild the extendable
        # classes: a registry built before would hold classes whose ``super()``
        # no longer matches (TypeError). Build the one of the test after.
        self.init_extendable_registry()
        self.addCleanup(self.reset_extendable_registry)
        self.se_adapter = FakeSeAdapter
        self.backend = self.env["se.backend"].create(
            {"name": "Fake SE", "tech_name": "fake_se", "backend_type": "fake"}
        )
        self.setup_records()

    def setup_records(self, backend=None):
        pass


class TestCategoryBindingBase(TestBindingIndexBase):
    def _prepare_category_index_values(self, backend=None):
        backend = backend or self.backend
        return {
            "name": "Category Index",
            "backend_id": backend.id,
            "model_id": self.env["ir.model"]
            .search([("model", "=", "product.category")], limit=1)
            .id,
            "lang_id": self.env.ref("base.lang_en").id,
            "serializer_type": "shopinvader_category_exports",
        }

    def setup_records(self, backend=None):
        rv = super().setup_records(backend=backend)
        backend = backend or self.backend
        # create an index for category model
        self.se_categ_index = self.env["se.index"].create(
            self._prepare_category_index_values(backend)
        )
        # create a binding + category alltogether
        self.category = self.env["product.category"].create({"name": "Test category"})
        self.category_binding = self.category._add_to_index(self.se_categ_index)
        return rv


class TestProductBindingBase(TestBindingIndexBase):
    def _prepare_product_index_values(self, backend=None):
        backend = backend or self.backend
        return {
            "name": "Product Index",
            "backend_id": backend.id,
            "model_id": self.env["ir.model"]
            .search([("model", "=", "product.product")], limit=1)
            .id,
            "lang_id": self.env.ref("base.lang_en").id,
            "serializer_type": "shopinvader_product_exports",
        }

    def _create_product(self):
        # same product as the demo data of shopinvader_product, which is not
        # loaded in tests
        color = self.env["product.attribute"].create({"name": "Color"})
        blue, white = self.env["product.attribute.value"].create(
            [
                {"name": "blue", "attribute_id": color.id},
                {"name": "white", "attribute_id": color.id},
            ]
        )
        template = self.env["product.template"].create(
            {
                "name": "Vortex Side Chair",
                "categ_id": self.env.ref("product.product_category_goods").id,
                "type": "consu",
                "attribute_line_ids": [
                    Command.create(
                        {
                            "attribute_id": color.id,
                            "value_ids": [Command.set([white.id, blue.id])],
                        }
                    )
                ],
            }
        )
        variants = template.product_variant_ids
        variants.filtered(
            lambda v: v.attribute_value_ids == white
        ).default_code = "VORCHAIR-002"
        product = variants.filtered(lambda v: v.attribute_value_ids == blue)
        product.default_code = "VORCHAIR-001"
        return product

    def setup_records(self, backend=None):
        rv = super().setup_records(backend=backend)
        backend = backend or self.backend
        # create an index for product model
        self.se_product_index = self.env["se.index"].create(
            self._prepare_product_index_values(backend)
        )
        # create a binding + product alltogether
        self.product = self._create_product()
        self.product_binding = self.product._add_to_index(self.se_product_index)
        self.product_expected = {
            "id": self.product.id,
            "name": self.product.name,
        }
        return rv
