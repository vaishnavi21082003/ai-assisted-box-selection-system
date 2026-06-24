from django.test import TestCase

from .models import Box, Order, OrderItem, Product
from .views import recommend_box_for_order


class BoxRecommendationTests(TestCase):
    def setUp(self):
        self.product_small = Product.objects.create(
            name="Small Widget",
            length=5,
            width=5,
            height=5,
            weight=0.5,
        )
        self.product_large = Product.objects.create(
            name="Large Widget",
            length=20,
            width=20,
            height=10,
            weight=3,
        )
        self.box_small = Box.objects.create(
            name="Small Box",
            inner_length=10,
            inner_width=10,
            inner_height=10,
            max_weight=5,
            cost=2,
        )
        self.box_large = Box.objects.create(
            name="Large Box",
            inner_length=30,
            inner_width=30,
            inner_height=20,
            max_weight=10,
            cost=4,
        )

    def test_recommends_small_box_for_light_order(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.product_small, quantity=2)
        recommendation = recommend_box_for_order(order)
        self.assertIsNotNone(recommendation)
        self.assertEqual(recommendation[0], self.box_small)

    def test_recommends_large_box_when_needed(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.product_large, quantity=1)
        recommendation = recommend_box_for_order(order)
        self.assertIsNotNone(recommendation)
        self.assertEqual(recommendation[0], self.box_large)

    def test_no_box_for_overweight_order(self):
        order = Order.objects.create()
        OrderItem.objects.create(order=order, product=self.product_large, quantity=4)
        recommendation = recommend_box_for_order(order)
        self.assertIsNone(recommendation)

    def test_create_order_and_recommend_box(self):
        response = self.client.post(
            "/orders/",
            data={
                "items": [
                    {"product_id": self.product_small.id, "quantity": 2}
                ]
            },
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201)
        data = response.json()
        self.assertIn("order_id", data)
        self.assertIsNotNone(data.get("box"))
        self.assertEqual(data["box"]["name"], self.box_small.name)
