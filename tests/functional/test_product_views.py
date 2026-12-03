from django.test import TestCase
from django.urls import reverse

from tests.factories import create_product


class ProductIndexViewTests(TestCase):
    def test_get_returns_200_with_product_template(self):
        response = self.client.get(reverse("product:index"))

        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "product/index.html")

    def test_lists_all_products_in_context(self):
        first = create_product(name="Notebook", price="3500.00")
        second = create_product(name="Mouse", price="50.00")

        response = self.client.get(reverse("product:index"))

        self.assertQuerySetEqual(
            response.context["products"],
            [first, second],
            ordered=False,
        )

    def test_renders_product_details(self):
        create_product(name="Teclado Mecânico", price="199.90")

        response = self.client.get(reverse("product:index"))

        self.assertContains(response, "Teclado Mecânico")
        self.assertContains(response, "199,90")

    def test_handles_empty_catalog(self):
        response = self.client.get(reverse("product:index"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["products"]), [])
