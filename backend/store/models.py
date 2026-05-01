from django.db import models


class Product(models.Model):
    name = models.CharField(max_length=200)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.CharField(max_length=100)
    image = models.URLField(default="https://via.placeholder.com/300")

    def __str__(self):
        return self.name


class Cart(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.product.name} x {self.quantity}"


class Order(models.Model):
    DELIVERY_CHOICES = [
        ("standard", "Standard Delivery"),
        ("express", "Express Delivery"),
    ]

    PAYMENT_CHOICES = [
        ("cod", "Cash on Delivery"),
        ("upi", "UPI / Online Payment"),
    ]

    STATUS_CHOICES = [
        ("placed", "Placed"),
        ("confirmed", "Confirmed"),
        ("packed", "Packed"),
        ("out_for_delivery", "Out for Delivery"),
        ("delivered", "Delivered"),
    ]

    total_amount = models.DecimalField(max_digits=10, decimal_places=2)

    customer_name = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)
    address = models.TextField(blank=True, null=True)

    delivery_type = models.CharField(
        max_length=20,
        choices=DELIVERY_CHOICES,
        default="standard",
    )

    payment_method = models.CharField(
        max_length=20,
        choices=PAYMENT_CHOICES,
        default="cod",
    )

    status = models.CharField(
        max_length=30,
        choices=STATUS_CHOICES,
        default="placed",
    )

    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Order #{self.id} - {self.status}"