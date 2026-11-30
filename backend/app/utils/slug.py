"""
MyShop - Slug Utility
======================
URL-friendly slug তৈরি করার helper function।
উদাহরণ: "Pondit Fashion House!" -> "pondit-fashion-house"
"""

import re


def slugify(text: str) -> str:
    """Text থেকে lowercase hyphen-separated URL slug তৈরি করে।"""
    cleaned = text.strip().lower()
    cleaned = re.sub(r"[^\w\s-]", "", cleaned)
    cleaned = re.sub(r"[\s_]+", "-", cleaned)
    cleaned = re.sub(r"-+", "-", cleaned).strip("-")
    return cleaned or "store"

