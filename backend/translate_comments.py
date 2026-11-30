#!/usr/bin/env python3
"""Translate Bengali comments to English in services/category_service.py"""

import re

filepath = "app/services/category_service.py"
with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

replacements = [
    ("Category এর business logic।", "Category business logic."),
    ('"""\n        নতুন ক্যাটাগরি তৈরি করে।\n        Slug খালি থাকলে নাম থেকে auto-generated হবে।\n        """', '"""\n        Creates a new category.\n        Slug will be auto-generated from name if empty.\n        """'),
    ("# Slug যাচাই", "# Slug validation"),
    ("# parent_id 문자열 → UUID", "# parent_id string → UUID"),
    ('detail="পreté ল此之前 parent_id সঠিক UUID নয়।"', 'detail="parent_id must be a valid UUID."'),
    ('"""\n        একক ক্যাটাগরি Details দেখায়।\n        """', '"""\n        Shows details of a single category.\n        """'),
    ('"""\n        Slug দিয়ে ক্যাটাগরি Details দেখায়।\n        """', '"""\n        Shows category details by slug.\n        """'),
    ('"""\n        সব ক্যাটাগরি লিস্ট দেয় pagination সহ।\n        """', '"""\n        Returns list of all categories with pagination.\n        """'),
    ('"""\n        ক্যাটাগরি আপডেট করে।\n        """', '"""\n        Updates a category.\n        """'),
    ("# Slug পরিবর্তন হলে unique check", "# Unique check if slug changes"),
    ('detail="parent_id সঠিক UUID নয়।"', 'detail="parent_id must be a valid UUID."'),
    ('"""\n        ক্যাটাগরি ডিলিট করে।\n        """', '"""\n        Deletes a category.\n        """'),
    ('detail=f"এই slug \'{slug}\' ইতিমধ্যে ব্যবহার করা হয়েছে।"', 'detail=f"This slug \'{slug}\' is already in use."'),
]

original = content
for old, new in replacements:
    content = content.replace(old, new)

if content != original:
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(content)
    print(f"✅ Translated: {filepath}")
else:
    print(f"⚠️  No changes: {filepath}")

# Check remaining Bengali
bengali_pattern = re.compile(r'[ঀ-৿]')
matches = bengali_pattern.findall(content)
if matches:
    print(f"⚠️  Bengali still in {filepath}: {set(matches)}")
else:
    print(f"✅ No Bengali in {filepath}")