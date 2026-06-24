from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    length = models.DecimalField(max_digits=7, decimal_places=2)
    width = models.DecimalField(max_digits=7, decimal_places=2)
    height = models.DecimalField(max_digits=7, decimal_places=2)
    weight = models.DecimalField(max_digits=7, decimal_places=2)

    def volume(self):
        return self.length * self.width * self.height

    def __str__(self):
        return self.name


class Box(models.Model):
    name = models.CharField(max_length=200)
    inner_length = models.DecimalField(max_digits=7, decimal_places=2)
    inner_width = models.DecimalField(max_digits=7, decimal_places=2)
    inner_height = models.DecimalField(max_digits=7, decimal_places=2)
    max_weight = models.DecimalField(max_digits=7, decimal_places=2)
    cost = models.DecimalField(max_digits=7, decimal_places=2)

    def inner_volume(self):
        return self.inner_length * self.inner_width * self.inner_height

    def __str__(self):
        return self.name


class Order(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)

    def total_weight(self):
        return sum(item.total_weight() for item in self.items.all())

    def total_volume(self):
        return sum(item.total_volume() for item in self.items.all())

    def __str__(self):
        return f"Order {self.pk}"


class OrderItem(models.Model):
    order = models.ForeignKey(Order, related_name="items", on_delete=models.CASCADE)
    product = models.ForeignKey(Product, on_delete=models.PROTECT)
    quantity = models.PositiveIntegerField(default=1)

    def total_weight(self):
        return self.product.weight * self.quantity

    def total_volume(self):
        return self.product.volume() * self.quantity

    def __str__(self):
        return f"{self.quantity} x {self.product.name}"
