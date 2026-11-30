import re
with open("app/services/category_service.py", "r", encoding="utf-8") as f:
    content = f.read()

replacements = [
    (""""""\n        নাম থেকে slug তৈরি করে (স explained ছোট হাতের অক্ষর, হাইফেন।\n    """", '"""\n        Generates slug from name (lowercase letters, hyphens).\n    """'),
]

for old, new in replacements:
    content = content.replace(old, new)

with open("app/services/category_service.py", "w", encoding="utf-8") as f:
    f.write(content)

print("Done category_service.py")