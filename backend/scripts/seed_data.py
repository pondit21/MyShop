"""
MyShop - Seed Data Script
============================
এই স্ক্রিপ্টটি ডাটাবেসে নিচের ডেটা যোগ করবে:
1. একটি ডিফল্ট User (vendor)
2. একটি Vendor store
3. Shorts ও Pant ক্যাটাগরি
4. নমুনা প্রোডাক্ট

চালু করার উপায়:
    cd backend
    python -m scripts.seed_data
"""

import uuid
from decimal import Decimal
from datetime import datetime, timezone

from app.db.database import engine, Session
from app.models.user import User
from app.models.vendor import Vendor
from app.models.category import Category
from app.models.product import Product
from app.core.security import hash_password
from sqlmodel import select


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


def seed():
    with Session(engine) as session:
        # ── ১. ইউজার তৈরি (vendor রোলে) ──────────────────────────────
        vendor_email = "vendor@myshop.com"
        existing_user = session.exec(
            select(User).where(User.email == vendor_email)
        ).first()

        if existing_user:
            print(f"⚠️  ইউজার ইতিমধ্যে আছে: {vendor_email}")
            user = existing_user
        else:
            user = User(
                full_name="MyShop Vendor",
                email=vendor_email,
                phone=None,
                hashed_password=hash_password("vendor123"),
                role="vendor",
                is_active=True,
                is_verified=True,
                created_at=utc_now(),
                updated_at=utc_now(),
            )
            session.add(user)
            session.commit()
            session.refresh(user)
            print(f"✅ ইউজার তৈরি হলো: {vendor_email} (id={user.id})")

        # ── ২. ভেন্ডর স্টোর তৈরি ─────────────────────────────────────
        existing_vendor = session.exec(
            select(Vendor).where(Vendor.user_id == user.id)
        ).first()

        if existing_vendor:
            print(f"⚠️  ভেন্ডর ইতিমধ্যে আছে: {existing_vendor.store_name}")
            vendor = existing_vendor
        else:
            vendor = Vendor(
                user_id=user.id,
                store_name="MyShop Default Store",
                store_slug="myshop-default-store",
                description="ডিফল্ট ভেন্ডর স্টোর — সিড ডেটা থেকে তৈরি",
                status="approved",
                commission_rate=Decimal("10.00"),
                balance=Decimal("0.00"),
                created_at=utc_now(),
                updated_at=utc_now(),
            )
            session.add(vendor)
            session.commit()
            session.refresh(vendor)
            print(f"✅ ভেন্ডর স্টোর তৈরি হলো: {vendor.store_name} (id={vendor.id})")

        # ── ৩. ক্যাটাগরি তৈরি ────────────────────────────────────────
        categories_data = [
            {
                "name": "Shorts",
                "slug": "shorts",
                "description": "Casual and sports shorts for men and women",
                "sort_order": 1,
                "is_active": True,
            },
            {
                "name": "Pant",
                "slug": "pant",
                "description": "Formal and casual pants / trousers",
                "sort_order": 2,
                "is_active": True,
            },
        ]

        category_objs = {}
        for cat_data in categories_data:
            existing = session.exec(
                select(Category).where(Category.slug == cat_data["slug"])
            ).first()

            if existing:
                print(f"⚠️  ক্যাটাগরি ইতিমধ্যে আছে: {cat_data['name']}")
                category_objs[cat_data["name"]] = existing
            else:
                cat = Category(
                    name=cat_data["name"],
                    slug=cat_data["slug"],
                    description=cat_data["description"],
                    sort_order=cat_data["sort_order"],
                    is_active=cat_data["is_active"],
                    created_at=utc_now(),
                    updated_at=utc_now(),
                )
                session.add(cat)
                session.commit()
                session.refresh(cat)
                category_objs[cat_data["name"]] = cat
                print(f"✅ ক্যাটাগরি তৈরি হলো: {cat_data['name']} (id={cat.id})")

        # ── ৪. প্রোডাক্ট তৈরি ─────────────────────────────────────────
        products_data = [
            # Shorts ক্যাটাগরি
            {
                "name": "Cotton Shorts",
                "slug": "cotton-shorts",
                "description": "Comfortable cotton shorts for daily wear",
                "short_description": "Soft cotton shorts",
                "sku": "COT-SHORT-001",
                "price": Decimal("800.00"),
                "sale_price": None,
                "cost_price": Decimal("400.00"),
                "stock_quantity": 50,
                "low_stock_threshold": 10,
                "category_name": "Shorts",
                "image_url": None,
                "status": "active",
                "is_featured": True,
                "is_digital": False,
                "tags": "cotton,casual,summer",
            },
            {
                "name": "Denim Shorts",
                "slug": "denim-shorts",
                "description": "Stylish denim shorts for casual outings",
                "short_description": "Trendy denim shorts",
                "sku": "DEN-SHORT-002",
                "price": Decimal("1200.00"),
                "sale_price": Decimal("999.00"),
                "cost_price": Decimal("600.00"),
                "stock_quantity": 30,
                "low_stock_threshold": 5,
                "category_name": "Shorts",
                "image_url": None,
                "status": "active",
                "is_featured": True,
                "is_digital": False,
                "tags": "denim,fashion,casual",
            },
            {
                "name": "Sports Shorts",
                "slug": "sports-shorts",
                "description": "Breathable sports shorts for gym and running",
                "short_description": "Athletic sports shorts",
                "sku": "SPT-SHORT-003",
                "price": Decimal("900.00"),
                "sale_price": None,
                "cost_price": Decimal("450.00"),
                "stock_quantity": 40,
                "low_stock_threshold": 8,
                "category_name": "Shorts",
                "image_url": None,
                "status": "active",
                "is_featured": False,
                "is_digital": False,
                "tags": "sports,gym,running",
            },
            # Pant ক্যাটাগরি
            {
                "name": "Formal Pant",
                "slug": "formal-pant",
                "description": "Elegant formal pant for office wear",
                "short_description": "Office formal trousers",
                "sku": "FOR-PANT-004",
                "price": Decimal("1500.00"),
                "sale_price": None,
                "cost_price": Decimal("750.00"),
                "stock_quantity": 40,
                "low_stock_threshold": 10,
                "category_name": "Pant",
                "image_url": None,
                "status": "active",
                "is_featured": True,
                "is_digital": False,
                "tags": "formal,office,business",
            },
            {
                "name": "Jeans Pant",
                "slug": "jeans-pant",
                "description": "Classic blue jeans pant",
                "short_description": "Comfortable denim jeans",
                "sku": "JNS-PANT-005",
                "price": Decimal("2000.00"),
                "sale_price": Decimal("1799.00"),
                "cost_price": Decimal("1000.00"),
                "stock_quantity": 60,
                "low_stock_threshold": 15,
                "category_name": "Pant",
                "image_url": None,
                "status": "active",
                "is_featured": True,
                "is_digital": False,
                "tags": "jeans,denim,casual",
            },
            {
                "name": "Cargo Pant",
                "slug": "cargo-pant",
                "description": "Durable cargo pant with multiple pockets",
                "short_description": "Tactical cargo pants",
                "sku": "CAR-PANT-006",
                "price": Decimal("1800.00"),
                "sale_price": None,
                "cost_price": Decimal("900.00"),
                "stock_quantity": 35,
                "low_stock_threshold": 8,
                "category_name": "Pant",
                "image_url": None,
                "status": "active",
                "is_featured": False,
                "is_digital": False,
                "tags": "cargo,tactical,outdoor",
            },
        ]

        for prod_data in products_data:
            existing = session.exec(
                select(Product).where(Product.slug == prod_data["slug"])
            ).first()

            if existing:
                print(f"⚠️  প্রোডাক্ট ইতিমধ্যে আছে: {prod_data['name']}")
                continue

            cat_obj = category_objs[prod_data["category_name"]]

            product = Product(
                name=prod_data["name"],
                slug=prod_data["slug"],
                description=prod_data["description"],
                short_description=prod_data["short_description"],
                sku=prod_data["sku"],
                price=prod_data["price"],
                sale_price=prod_data["sale_price"],
                cost_price=prod_data["cost_price"],
                stock_quantity=prod_data["stock_quantity"],
                low_stock_threshold=prod_data["low_stock_threshold"],
                category_id=cat_obj.id,
                vendor_id=vendor.id,
                image_url=prod_data["image_url"],
                status=prod_data["status"],
                is_featured=prod_data["is_featured"],
                is_digital=prod_data["is_digital"],
                tags=prod_data["tags"],
                is_active=True,
                created_at=utc_now(),
                updated_at=utc_now(),
            )
            session.add(product)
            session.commit()
            session.refresh(product)
            print(f"✅ প্রোডাক্ট তৈরি হলো: {prod_data['name']} (id={product.id})")

        print("\n🎉 সিড ডেটা সফলভাবে লোড হলো!")
        print(f"   ভেন্ডর ইমেইল: {vendor_email}")
        print(f"   ভেন্ডর পাসওয়ার্ড: vendor123")
        print(f"   ক্যাটাগরি: Shorts, Pant")
        print(f"   প্রোডাক্ট: Cotton Shorts, Denim Shorts, Sports Shorts, Formal Pant, Jeans Pant, Cargo Pant")


if __name__ == "__main__":
    seed()