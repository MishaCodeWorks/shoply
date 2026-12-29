from django.db import models
from django.contrib.auth.models import User
from docutils.nodes import pending
from django.core.validators import MinValueValidator


# Create your models here.
class Category(models.Model):
    name = models.CharField(max_length=100)
    parent_category = models.ForeignKey('self', on_delete=models.SET_NULL, null=True, blank=True, related_name='children')

    def __str__(self):
        return self.name


class Product(models.Model):
    name = models.CharField(max_length=200)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to='products')

    def __str__(self):
        return self.name


class Order(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    STATUS_CHOICES = [
        ('pending', 'Очікується'),
        ('processing', 'В процесі'),
        ('shipped', 'Відправлено'),
        ('delivered', 'Доставлено'),
        ('cancelled', 'Скасовано'),
    ]
    status = models.CharField(max_length=10, default='pending', choices=STATUS_CHOICES)
    first_name = models.CharField(max_length=25)
    last_name = models.CharField(max_length=25)
    phone = models.CharField(max_length=20)
    delivery_address = models.CharField(max_length=70)


class OrderItem(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    quantity = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=10, decimal_places=2)

    def save(self, *args, **kwargs):
        if self.pk is None:
            product_price = self.product.price
            self.price = product_price

        self.full_clean()
        super().save(*args, **kwargs)

        items = self.order.items.all()
        total = 0

        for item in items:
            total += item.quantity * item.price

        self.order.total_price = total
        self.order.save()

    def delete(self, *args, **kwargs):
        order = self.order

        super().delete(*args, **kwargs)
        items = order.items.all()
        total = 0

        for item in items:
            total += item.quantity * item.price

        order.total_price = total
        order.save()
