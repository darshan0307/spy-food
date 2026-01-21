from django.db import models
from django.contrib.auth.models import AbstractUser, Group, Permission, User
from django.conf import settings
from django.utils.text import slugify


# Create your models here.
class CustomUser(AbstractUser):
    email = models.EmailField(unique=True)

    groups = models.ManyToManyField(
        Group,
        related_name='customuser_groups',
        blank=True
    )
    user_permissions = models.ManyToManyField(
        Permission,
        related_name='customuser_permissions',
        blank=True
    )

    USERNAME_FIELD = "email"
    REQUIRED_FIELDS = ["username"]

    def __str__(self):
        return self.email


User = settings.AUTH_USER_MODEL

class Food(models.Model):
    title = models.CharField(max_length=255)
    full_description = models.TextField(blank=True)
    price_original = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    price_discounted = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    image = models.ImageField(upload_to="Food_images/")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    # tags = models.ManyToManyField("CourseTag", blank=True, related_name="courses")

class Cart(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Cart of {self.user}"


# -------------------- CART ITEM --------------------
class CartItem(models.Model):
    cart = models.ForeignKey(Cart, on_delete=models.CASCADE)
    course = models.ForeignKey(Food, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)

    class Meta:
        unique_together = ("cart", "course")

    def __str__(self):
        return self.course.title
