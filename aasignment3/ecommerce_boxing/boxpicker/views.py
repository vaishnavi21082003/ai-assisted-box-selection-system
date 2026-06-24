import json

from django.http import JsonResponse
from django.views import View

from .models import Box, Order, OrderItem, Product


class HomeView(View):
    def get(self, request):
        return JsonResponse(
            {
                "message": "Welcome to the boxpicker API.",
                "endpoints": {
                    "create_order": "/orders/",
                    "recommendation": "/recommendation/?order_id=<id>",
                },
            }
        )


class BoxRecommendationView(View):
    def get(self, request):
        order_id = request.GET.get("order_id")
        if not order_id:
            return JsonResponse({"error": "order_id is required"}, status=400)

        try:
            order = Order.objects.get(pk=order_id)
        except Order.DoesNotExist:
            return JsonResponse({"error": "order not found"}, status=404)

        recommendation = recommend_box_for_order(order)
        if not recommendation:
            return JsonResponse({"error": "no suitable box found"}, status=404)

        box, reason = recommendation
        response = {
            "box": {
                "id": box.id,
                "name": box.name,
                "inner_length": str(box.inner_length),
                "inner_width": str(box.inner_width),
                "inner_height": str(box.inner_height),
                "max_weight": str(box.max_weight),
                "cost": str(box.cost),
            },
            "reason": reason,
        }
        return JsonResponse(response)


class OrderCreateView(View):
    def post(self, request):
        try:
            payload = json.loads(request.body.decode("utf-8"))
        except json.JSONDecodeError:
            return JsonResponse({"error": "invalid JSON"}, status=400)

        items = payload.get("items")
        if not isinstance(items, list) or not items:
            return JsonResponse({"error": "items list is required"}, status=400)

        validated_items = []
        for item in items:
            if not isinstance(item, dict):
                return JsonResponse({"error": "each item must be an object"}, status=400)

            product_id = item.get("product_id")
            quantity = item.get("quantity", 1)
            if not product_id:
                return JsonResponse({"error": "product_id is required for each item"}, status=400)
            if not isinstance(quantity, int) or quantity < 1:
                return JsonResponse({"error": "quantity must be a positive integer"}, status=400)

            try:
                product = Product.objects.get(pk=product_id)
            except Product.DoesNotExist:
                return JsonResponse({"error": f"product {product_id} not found"}, status=404)

            validated_items.append((product, quantity))

        order = Order.objects.create()
        for product, quantity in validated_items:
            OrderItem.objects.create(order=order, product=product, quantity=quantity)

        recommendation = recommend_box_for_order(order)
        response = {"order_id": order.id}
        if recommendation:
            box, reason = recommendation
            response.update(
                {
                    "box": {
                        "id": box.id,
                        "name": box.name,
                        "inner_length": str(box.inner_length),
                        "inner_width": str(box.inner_width),
                        "inner_height": str(box.inner_height),
                        "max_weight": str(box.max_weight),
                        "cost": str(box.cost),
                    },
                    "reason": reason,
                }
            )
        else:
            response.update({"box": None, "reason": "no suitable box found"})

        return JsonResponse(response, status=201)


def recommend_box_for_order(order):
    total_weight = order.total_weight()
    total_volume = order.total_volume()
    boxes = Box.objects.filter(max_weight__gte=total_weight)
    candidates = []

    for box in boxes:
        if box.inner_volume() >= total_volume:
            candidates.append((box, box.inner_volume()))

    candidates.sort(key=lambda item: (item[1], item[0].cost))
    if not candidates:
        return None

    best_box = candidates[0][0]
    reason = (
        "Selected smallest box by volume and cost that fits the order weight and volume."
    )
    return best_box, reason
