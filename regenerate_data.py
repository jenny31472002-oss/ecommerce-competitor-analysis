"""Regenerate demo data with realistic market patterns for GCC market."""
import random
from datetime import datetime, timedelta

import numpy as np
import pandas as pd

random.seed(42)
np.random.seed(42)

NUM_DAYS = 90
START_DATE = datetime(2025, 4, 15)

# ─── Product profiles ───
PRODUCTS = {
    "Apple AirPods Pro 2": {
        "base_price": 829,
        "volatility": 0.03,
        "discount_floor": 5,
        "discount_ceiling": 18,
        "promo_prob": 0.08,
        "rating": 4.5,
        "review_count": 12345,
        "battery": 30,
        "anc": "自适应降噪",
        "water_resistance": "IPX4",
        "weight": 47,
        "connection": "Bluetooth 5.3",
        "target_user": "苹果生态用户",
        "release": "2022-09",
        "seller": "Amazon AE",
    },
    "Samsung Galaxy Buds2 Pro": {
        "base_price": 499,
        "volatility": 0.05,
        "discount_floor": 10,
        "discount_ceiling": 35,
        "promo_prob": 0.15,
        "rating": 4.2,
        "review_count": 8210,
        "battery": 29,
        "anc": "智能降噪",
        "water_resistance": "IPX7",
        "weight": 47,
        "connection": "Bluetooth 5.3",
        "target_user": "安卓旗舰用户",
        "release": "2022-08",
        "seller": "Samsung KSA",
    },
    "Sony WH-1000XM5": {
        "base_price": 1499,
        "volatility": 0.02,
        "discount_floor": 5,
        "discount_ceiling": 15,
        "promo_prob": 0.05,
        "rating": 4.7,
        "review_count": 5678,
        "battery": 40,
        "anc": "旗舰级降噪",
        "water_resistance": "无",
        "weight": 250,
        "connection": "Bluetooth 5.2",
        "target_user": "音质发烧友",
        "release": "2022-05",
        "seller": "Sony ME",
    },
    "Anker Soundcore Life P3": {
        "base_price": 199,
        "volatility": 0.08,
        "discount_floor": 15,
        "discount_ceiling": 50,
        "promo_prob": 0.25,
        "rating": 4.0,
        "review_count": 3456,
        "battery": 35,
        "anc": "混合降噪",
        "water_resistance": "IPX5",
        "weight": 45,
        "connection": "Bluetooth 5.2",
        "target_user": "性价比用户",
        "release": "2021-10",
        "seller": "AnkerDirect",
    },
}


def generate_price_series(base_price, volatility, promo_prob, n_days):
    """Generate realistic price series with occasional promotions."""
    prices = []
    price = base_price
    for i in range(n_days):
        # Random walk
        change = np.random.normal(0, volatility * base_price)
        price += change

        # Occasional promotion event
        if np.random.random() < promo_prob:
            price *= 0.85  # 15% off

        # Mean reversion toward base price
        price += (base_price - price) * 0.05

        # Clamp
        price = max(base_price * 0.7, min(base_price * 1.1, price))
        prices.append(round(price))
    return prices


def generate_discount_series(floor, ceiling, promo_prob, n_days):
    """Generate discount percentages."""
    discounts = []
    for i in range(n_days):
        base_discount = np.random.uniform(floor, ceiling)
        if np.random.random() < promo_prob:
            base_discount *= 1.5
        discounts.append(round(min(base_discount, ceiling * 1.8), 1))
    return discounts


rows = []
dates = [START_DATE + timedelta(days=i) for i in range(NUM_DAYS)]

for product_name, profile in PRODUCTS.items():
    prices = generate_price_series(
        profile["base_price"],
        profile["volatility"],
        profile["promo_prob"],
        NUM_DAYS,
    )
    discounts = generate_discount_series(
        profile["discount_floor"],
        profile["discount_ceiling"],
        profile["promo_prob"],
        NUM_DAYS,
    )
    for i, date in enumerate(dates):
        rows.append(
            {
                "product_name": product_name,
                "price": prices[i],
                "discount": discounts[i],
                "date": date.strftime("%Y-%m-%d"),
            }
        )

df = pd.DataFrame(rows)
df.to_csv("competitor_data.csv", index=False)
print(f"Generated {len(df)} price records → competitor_data.csv")

# ─── Product info (static attributes) ───
info_rows = []
for product_name, profile in PRODUCTS.items():
    info_rows.append(
        {
            "product_name": product_name,
            "rating": profile["rating"],
            "review_count": profile["review_count"],
            "battery_hours": profile["battery"],
            "anc_type": profile["anc"],
            "water_resistance": profile["water_resistance"],
            "weight_g": profile["weight"],
            "connection": profile["connection"],
            "target_user": profile["target_user"],
            "release_date": profile["release"],
            "seller": profile["seller"],
            "base_price_aed": profile["base_price"],
        }
    )

info_df = pd.DataFrame(info_rows)
info_df.to_csv("product_info.csv", index=False)
print(f"Generated {len(info_df)} product profile records → product_info.csv")

# ─── Append more reviews ───
from datetime import datetime

# Bilingual review templates
REVIEW_TEMPLATES = [
    # English - Positive
    "Amazing product! The {} exceeded my expectations. Highly recommended for anyone in Dubai.",
    "Great value for money. Best {} I've bought this year.",
    "The {} is incredible. Sound quality is top notch. Fast delivery from Amazon AE.",
    "Perfect for daily use. {} works flawlessly with my devices.",
    "Love the {} design. Very comfortable and premium feel.",
    "Excellent ANC performance. {} is great for commuting in the metro.",
    "Battery life is impressive on the {}. Lasts me all week.",
    "Best {} in this price range. Very happy with my purchase.",
    "The {} pairs instantly and stays connected. No dropouts at all.",
    "Super comfortable to wear for long hours. {} is a game changer.",
    # English - Negative
    "Not worth the price. {} is too expensive for what it offers.",
    "The {} has connectivity issues. Keeps disconnecting from my phone.",
    "Disappointed with the {} build quality. Expected better for the price.",
    "Battery drains too fast on the {}. Needs improvement.",
    "The {} ANC is average at best. Doesn't block much noise.",
    # English - Mixed
    "Good {} overall but could be better. Sound quality is decent.",
    "Decent {} for the price. Not premium but gets the job done.",
    # Arabic - Positive
    "منتج رائع! {} جودة الصوت ممتازة والتوصيل سريع من أمازون",
    "أنصح بشدة بشراء {}. سعره مناسب وجودته عالية",
    "{} مريحة جداً للاستخدام اليومي. أحب التصميم",
    "جودة {} لا تصدق. أفضل سماعة اشتريتها هذا العام",
    "{} ممتازة لعزل الصوت. مناسبة للاستخدام في الأماكن المزدحمة",
    # Arabic - Negative
    "سعر {} مرتفع مقارنة بالمنافسين. الجودة مقبولة",
    "{} مشكلة في الاتصال. ينفصل بشكل متكرر",
    "البطارية في {} ضعيفة. تحتاج تحسين",
]

# Generate 20 reviews per product (some overlap with existing)
new_reviews = []
for product_name in PRODUCTS:
    selected = np.random.choice(REVIEW_TEMPLATES, size=20, replace=False)
    for template in selected:
        placeholder = "السماعة" if any(
            c in template for c in "أنصحمنتجرائعممتازةمريحةجودةسعرالمساعةالبطارية"
        ) else "earphones"
        review_text = template.format(placeholder) if "{}" in template else template
        new_reviews.append({"product_name": product_name, "reviews": review_text})

reviews_df = pd.DataFrame(new_reviews)
reviews_df.sort_values(by=["product_name"], inplace=True)
reviews_df.drop_duplicates(inplace=True)
reviews_df.dropna(inplace=True)
reviews_df.to_csv("reviews.csv", index=False)
print(f"Generated {len(reviews_df)} reviews → reviews.csv")
