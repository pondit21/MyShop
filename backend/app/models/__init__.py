"""
MyShop - All Models Registry
==============================
এই file টি সব models import করে।
SQLModel.metadata.create_all() সব table তৈরি করতে এই imports দরকার।

নতুন model তৈরি করলে এখানে import যোগ করতে হবে।
"""

from app.models.user import User
from app.models.vendor import Vendor
from app.models.category import Category
from app.models.product import Product
from app.models.order import Order, OrderItem
from app.models.payment import Payment

__all__ = [
    "User",
    "Vendor",
    "Category",
    "Product",
    "Order",
    "OrderItem",
    "Payment",
]
