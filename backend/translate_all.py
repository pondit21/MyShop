#!/usr/bin/env python3
"""Translate all Bengali comments to English."""

import re

def fix_file(filepath, replacements):
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()
    original = content
    for old, new in replacements:
        content = content.replace(old, new)
    if content != original:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f"✅ Fixed: {filepath}")
    else:
        print(f"⚠️  No changes: {filepath}")

# Fix category_service.py
fix_file("app/services/category_service.py", [
    ("Category business logic।", "Category business logic."),
    ('detail="পreté ল此之前 parent_id সঠিক UUID নয়।"', 'detail="parent_id must be a valid UUID."'),
    ('detail="parent_id সঠিক UUID নয়।"', 'detail="parent_id must be a valid UUID."'),
    ('detail=f"এই slug \'{slug}\' ইতিমধ্যে ব্যবহার করা হয়েছে।"', 'detail=f"This slug \'{slug}\' is already in use."'),
])

# Fix product_service.py
fix_file("app/services/product_service.py", [
    ("Product এর business logic।", "Product business logic."),
    ('detail="vendor_id সঠিক UUID নয়।"', 'detail="vendor_id must be a valid UUID."'),
    ('detail="category_id সঠিক UUID নয়।"', 'detail="category_id must be a valid UUID."'),
    ('detail=f"এই slug \'{slug}\' ইতিমধ্যে ব্যবহার করা হয়েছে।"', 'detail=f"This slug \'{slug}\' is already in use."'),
])

# Fix categories.py
fix_file("app/api/v1/categories.py", [
    ('detail="সঠিক category_id দিন (UUID ফরম্যাটে)।"', 'detail="Please provide correct category_id (UUID format)."'),
])

# Fix products.py
fix_file("app/api/v1/products.py", [
    ('detail="সঠিক product_id দিন (UUID ফরম্যাটে)।"', 'detail="Please provide correct product_id (UUID format)."'),
])

# Fix seed_data.py
fix_file("app/scripts/seed_data.py", [
    ('print(f"⚠️  ইউজার ইতিমধ্যে আছে: {vendor_email}")', 'print(f"⚠️  User already exists: {vendor_email}")'),
    ('print(f"✅ ইউজার তৈরি হলো: {vendor_email} (id={user.id})")', 'print(f"✅ User created: {vendor_email} (id={user.id})")'),
    ('print(f"⚠️  ভেন্ডর ইতিমধ্যে আছে: {existing_vendor.store_name}")', 'print(f"⚠️  Vendor already exists: {existing_vendor.store_name}")'),
    ('print(f"✅ ভেন্ডর স্টোর তৈরি হলো: {vendor.store_name} (id={vendor.id})")', 'print(f"✅ Vendor store created: {vendor.store_name} (id={vendor.id})")'),
    ('print(f"⚠️  ক্যাটাগরি ইতিমধ্যে আছে: {cat_data[\'name\']}")', 'print(f"⚠️  Category already exists: {cat_data[\'name\']}")'),
    ('print(f"✅ ক্যাটাগরি তৈরি হলো: {cat_data[\'name\']} (id={cat.id})")', 'print(f"✅ Category created: {cat_data[\'name\']} (id={cat.id})")'),
    ('print(f"⚠️  প্রোডাক্ট ইতিমধ্যে আছে: {prod_data[\'name\']}")', 'print(f"⚠️  Product already exists: {prod_data[\'name\']}")'),
    ('print(f"✅ প্রোডাক্ট তৈরি হলো: {prod_data[\'name\']} (id={product.id})")', 'print(f"✅ Product created: {prod_data[\'name\']} (id={product.id})")'),
    ('print("\\n🎉 সিড ডেটা সফলভাবে লোড হলো!")', 'print("\\n🎉 Seed data loaded successfully!")'),
    ('print(f"   ভেন্ডর ইমেইল: {vendor_email}")', 'print(f"   Vendor email: {vendor_email}")'),
    ('print(f"   ভেন্ডর পাসওয়ার্ড: vendor123")', 'print(f"   Vendor password: vendor123")'),
    ('print(f"   ক্যাটাগরি: Shorts, Pant")', 'print(f"   Categories: Shorts, Pant")'),
    ('print(f"   প্রোডাক্ট: Cotton Shorts, Denim Shorts, Sports Shorts, Formal Pant, Jeans Pant, Cargo Pant")', 'print(f"   Products: Cotton Shorts, Denim Shorts, Sports Shorts, Formal Pant, Jeans Pant, Cargo Pant")'),
])

# Check remaining Bengali
import os
bengali_pattern = re.compile(r'[ঀ-৿]')
print("\n--- Checking remaining Bengali ---")
for root, dirs, files in os.walk("app"):
    for f in files:
        if f.endswith('.py'):
            path = os.path.join(root, f)
            with open(path, 'r', encoding='utf-8') as fh:
                content = fh.read()
            matches = bengali_pattern.findall(content)
            if matches:
                print(f"⚠️  Bengali in {path}: {set(matches)}")
print("Done!")