"""
Product catalog for Amazon.ae competitive analysis.
Each product has: name, tier, base_price_aed, specs (category-specific), and a placeholder ASIN
to be discovered via Rainforest API.
"""

# Each product: dict with name, tier, base_price, rating, review_count,
# seller_type, listing_quality, ad_spend_estimate, social_mentions,
# usp, warranty_months, specs (category-specific columns), asin (placeholder/real)

PHONE_PRODUCTS = [
    {"name": "Samsung Galaxy S24 Ultra", "tier": "core", "base_price": 4299, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "Medium", "social_mentions": 972,
     "usp": "Built-in S Pen + Galaxy AI features", "warranty_months": 12, "asin": "B0CQYYD4S6",
     "specs": {"processor": "Snapdragon 8 Gen 3", "ram": "12 GB", "storage": "512 GB", "camera": "200 MP + 50 MP + 12 MP",
               "screen": "6.8\" QHD+ 120Hz", "battery": "5000 mAh", "os": "Android 14 / One UI 6.1", "weight": "232 g",
               "waterproof": "IP68", "release": "2024-01"}},
    {"name": "iPhone 15 Pro Max", "tier": "benchmark", "base_price": 5099, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 9, "ad_spend_estimate": "High", "social_mentions": 1489,
     "usp": "A17 Pro chip + Pro camera system + iOS ecosystem", "warranty_months": 24, "asin": "B0CHXLGXHQ",
     "specs": {"processor": "A17 Pro", "ram": "8 GB", "storage": "256 GB", "camera": "48 MP + 12 MP + 12 MP",
               "screen": "6.7\" OLED 120Hz", "battery": "4422 mAh", "os": "iOS 17", "weight": "221 g",
               "waterproof": "IP68", "release": "2023-09"}},
    {"name": "Google Pixel 8 Pro", "tier": "potential", "base_price": 3599, "rating": 0, "review_count": 0,
     "seller_type": "Authorized Reseller", "listing_quality_score": 5, "ad_spend_estimate": "Low", "social_mentions": 200,
     "usp": "Google AI photography + 7-year OS updates", "warranty_months": 12, "asin": "",
     "specs": {"processor": "Google Tensor G3", "ram": "12 GB", "storage": "128 GB", "camera": "50 MP + 48 MP + 48 MP",
               "screen": "6.7\" LTPO 120Hz", "battery": "5050 mAh", "os": "Android 14", "weight": "213 g",
               "waterproof": "IP68", "release": "2023-10"}},
    {"name": "OnePlus 12", "tier": "core", "base_price": 2999, "rating": 0, "review_count": 0,
     "seller_type": "Authorized Reseller", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 467,
     "usp": "Flagship killer pricing + 100W fast charging", "warranty_months": 12, "asin": "B0CQPM5WMB",
     "specs": {"processor": "Snapdragon 8 Gen 3", "ram": "16 GB", "storage": "256 GB", "camera": "50 MP + 48 MP + 64 MP",
               "screen": "6.82\" QHD+ 120Hz", "battery": "5400 mAh", "os": "Android 14 / OxygenOS 14", "weight": "220 g",
               "waterproof": "IP65", "release": "2023-12"}},
]

EARPHONE_PRODUCTS = [
    {"name": "Anker Soundcore Liberty 4 NC", "tier": "core", "base_price": 399, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 680,
     "usp": "Best mid-range ANC + customizable EQ + HearID", "warranty_months": 12, "asin": "B0BZV4QFP8",
     "specs": {"battery_hours": "10", "anc_type": "Adaptive ANC", "water_resistance": "IPX4", "weight_g": "48",
               "connection": "Bluetooth 5.3", "target_user": "Value-conscious quality users", "seller": "AnkerDirect",
               "release_date": "2023-08"}},
    {"name": "Apple AirPods Pro 2", "tier": "benchmark", "base_price": 829, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 1660,
     "usp": "Seamless Apple ecosystem + best-in-class ANC", "warranty_months": 24, "asin": "B0CHX7S6GB",
     "specs": {"battery_hours": "30", "anc_type": "Adaptive ANC", "water_resistance": "IPX4", "weight_g": "47",
               "connection": "Bluetooth 5.3", "target_user": "Apple ecosystem users", "seller": "Amazon AE",
               "release_date": "2022-09"}},
    {"name": "Samsung Galaxy Buds2 Pro", "tier": "core", "base_price": 499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 320,
     "usp": "Hi-Fi audio + Samsung ecosystem integration", "warranty_months": 12, "asin": "B0B8J1ZMPX",
     "specs": {"battery_hours": "29", "anc_type": "Smart ANC", "water_resistance": "IPX7", "weight_g": "47",
               "connection": "Bluetooth 5.3", "target_user": "Android flagship users", "seller": "Samsung KSA",
               "release_date": "2022-08"}},
    {"name": "Sony WH-1000XM5", "tier": "benchmark", "base_price": 1499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 921,
     "usp": "Industry-leading noise cancellation + 40h battery", "warranty_months": 24, "asin": "B09ZFD9CBB",
     "specs": {"battery_hours": "40", "anc_type": "Premium ANC", "water_resistance": "None", "weight_g": "250",
               "connection": "Bluetooth 5.2", "target_user": "Audiophiles", "seller": "Sony ME",
               "release_date": "2022-05"}},
    {"name": "Anker Soundcore Life P3", "tier": "potential", "base_price": 199, "rating": 0, "review_count": 0,
     "seller_type": "Third Party", "listing_quality_score": 6, "ad_spend_estimate": "Low", "social_mentions": 252,
     "usp": "Best value ANC + customizable EQ", "warranty_months": 12, "asin": "B093SLWMS7",
     "specs": {"battery_hours": "35", "anc_type": "Hybrid ANC", "water_resistance": "IPX5", "weight_g": "45",
               "connection": "Bluetooth 5.2", "target_user": "Value seekers", "seller": "AnkerDirect",
               "release_date": "2021-10"}},
]

CHARGER_PRODUCTS = [
    {"name": "Anker GaNPrime 737", "tier": "core", "base_price": 349, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 1250,
     "usp": "140W GaN II total output + universal laptop/phone/tablet charging", "warranty_months": 18, "asin": "B09VZLX5Y4",
     "specs": {"wattage": "140", "ports": "2 USB-C + 1 USB-A", "gan_tech": "GaN II", "cable_included": "240W USB-C cable",
               "safety_features": "ActiveShield 2.0, surge protection", "charger_weight_g": "282"}},
    {"name": "Samsung 65W Trio", "tier": "benchmark", "base_price": 299, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 780,
     "usp": "Super Fast Charging 2.0 + Samsung ecosystem compatibility", "warranty_months": 12, "asin": "B0GQ51RG4F",
     "specs": {"wattage": "65", "ports": "2 USB-C + 1 USB-A", "gan_tech": "GaN", "cable_included": "Cable not included",
               "safety_features": "Overheat protection, PSE certified", "charger_weight_g": "195"}},
    {"name": "Belkin BoostCharge Pro", "tier": "benchmark", "base_price": 379, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "Medium", "social_mentions": 620,
     "usp": "Apple certified + premium GaN design + 3-port fast charging", "warranty_months": 24, "asin": "B0C4FYH4YM",
     "specs": {"wattage": "108", "ports": "2 USB-C", "gan_tech": "GaN", "cable_included": "USB-C cable included",
               "safety_features": "Apple MFi certified, overcurrent protection", "charger_weight_g": "230"}},
    {"name": "Ugreen Nexode 100W", "tier": "potential", "base_price": 199, "rating": 0, "review_count": 0,
     "seller_type": "Third Party", "listing_quality_score": 6, "ad_spend_estimate": "Low", "social_mentions": 1100,
     "usp": "Best price-performance GaN charger + 4-port total 100W", "warranty_months": 12, "asin": "B0CCXVG3DD",
     "specs": {"wattage": "100", "ports": "2 USB-C + 2 USB-A", "gan_tech": "GaN", "cable_included": "100W USB-C cable included",
               "safety_features": "Overvoltage protection, temperature control", "charger_weight_g": "215"}},
]

POWERBANK_PRODUCTS = [
    {"name": "Anker PowerCore 737", "tier": "core", "base_price": 449, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 1480,
     "usp": "140W total output + 24K mAh + digital display + laptop charging", "warranty_months": 18, "asin": "B09VPHVT2Z",
     "specs": {"capacity_mah": "24000", "power_output_w": "140", "pb_ports": "2 USB-C + 1 USB-A",
               "fast_charge_protocol": "PD 3.1 + QC 4+", "battery_type": "Li-Ion", "pb_weight_g": "652", "passthrough": "Yes"}},
    {"name": "Xiaomi 20000mAh", "tier": "benchmark", "base_price": 179, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 2100,
     "usp": "Best value 20K + 50W dual direction fast charge + compact design", "warranty_months": 6, "asin": "",
     "specs": {"capacity_mah": "20000", "power_output_w": "50", "pb_ports": "2 USB-C + 1 USB-A",
               "fast_charge_protocol": "PD 3.0 + QC 3.0", "battery_type": "Li-Polymer", "pb_weight_g": "432", "passthrough": "No"}},
    {"name": "Samsung 10000mAh", "tier": "benchmark", "base_price": 229, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "Medium", "social_mentions": 890,
     "usp": "Samsung official + 25W super fast charging + wireless charging pad", "warranty_months": 12, "asin": "B0BZD2C4LV",
     "specs": {"capacity_mah": "10000", "power_output_w": "25", "pb_ports": "1 USB-C + 1 USB-A",
               "fast_charge_protocol": "Samsung Super Fast Charging + PD", "battery_type": "Li-Ion", "pb_weight_g": "238", "passthrough": "No"}},
    {"name": "Ugreen 145W Power Bank", "tier": "potential", "base_price": 329, "rating": 0, "review_count": 0,
     "seller_type": "Third Party", "listing_quality_score": 6, "ad_spend_estimate": "Low", "social_mentions": 580,
     "usp": "145W max output + 20K mAh + digital display + affordable", "warranty_months": 12, "asin": "B0D4F34SB4",
     "specs": {"capacity_mah": "20000", "power_output_w": "145", "pb_ports": "2 USB-C + 1 USB-A",
               "fast_charge_protocol": "PD 3.1 + QC 4+", "battery_type": "Li-Ion", "pb_weight_g": "560", "passthrough": "Yes"}},
]

SPEAKER_PRODUCTS = [
    {"name": "Anker Soundcore Motion X600", "tier": "core", "base_price": 549, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 1050,
     "usp": "Spatial audio + 50W stereo + IPX7 + Hi-Res certified", "warranty_months": 18, "asin": "B0BWXM3RRK",
     "specs": {"speaker_power_output_w": "50", "frequency_range": "50Hz-40kHz", "speaker_battery_hours": "12",
               "speaker_waterproof": "IPX7", "speaker_connectivity": "Bluetooth 5.3 + AUX + USB-C audio",
               "drivers_config": "4 drivers + 2 passive radiators", "speaker_weight_g": "2100"}},
    {"name": "JBL Charge 5", "tier": "benchmark", "base_price": 649, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 2100,
     "usp": "JBL Original Pro Sound + 20h battery + IP67 + PartyBoost", "warranty_months": 12, "asin": "B08VDGMBGP",
     "specs": {"speaker_power_output_w": "40", "frequency_range": "60Hz-20kHz", "speaker_battery_hours": "20",
               "speaker_waterproof": "IP67", "speaker_connectivity": "Bluetooth 5.1 + AUX",
               "drivers_config": "1 woofer + 1 tweeter + 2 passive radiators", "speaker_weight_g": "2100"}},
    {"name": "Sony SRS-XG300", "tier": "benchmark", "base_price": 799, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "Medium", "social_mentions": 780,
     "usp": "X-Balanced speaker + 25h battery + IP67 + Mega Bass", "warranty_months": 12, "asin": "B0B1JCXRLX",
     "specs": {"speaker_power_output_w": "30", "frequency_range": "20Hz-20kHz", "speaker_battery_hours": "25",
               "speaker_waterproof": "IP67", "speaker_connectivity": "Bluetooth 5.2 + NFC + AUX",
               "drivers_config": "X-Balanced speaker + dual passive radiators", "speaker_weight_g": "2800"}},
    {"name": "Marshall Emberton III", "tier": "potential", "base_price": 549, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Low", "social_mentions": 560,
     "usp": "Signature Marshall design + True Stereophonic + 30h + IP67", "warranty_months": 24, "asin": "B0DT1CZ58V",
     "specs": {"speaker_power_output_w": "20", "frequency_range": "60Hz-20kHz", "speaker_battery_hours": "30",
               "speaker_waterproof": "IP67", "speaker_connectivity": "Bluetooth 5.3 + AUX",
               "drivers_config": "2 x 2\" full range + 2 passive radiators", "speaker_weight_g": "1500"}},
]

VACUUM_PRODUCTS = [
    {"name": "eufy RoboVac X9 Pro", "tier": "core", "base_price": 2499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "High", "social_mentions": 890,
     "usp": "iPath Laser Navigation + 5000Pa + auto-empty + self-cleaning mop", "warranty_months": 12, "asin": "B0BPL6F9P5",
     "specs": {"suction_pa": "5000", "battery_minutes": "180", "dust_bin_ml": "400", "mapping_type": "LiDAR Laser Navigation",
               "auto_empty": "Yes - 3L auto-empty station", "mopping": "Self-cleaning mop + water tank 250ml",
               "height_mm": "97"}},
    {"name": "Xiaomi Robot Vacuum X20", "tier": "benchmark", "base_price": 2199, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 1200,
     "usp": "LDS navigation + 4000Pa + 3D obstacle avoidance + auto-empty", "warranty_months": 6, "asin": "B0D4VF1KX1",
     "specs": {"suction_pa": "4000", "battery_minutes": "150", "dust_bin_ml": "350", "mapping_type": "LDS Laser + 3D CrossAI",
               "auto_empty": "Yes - 2.5L auto-empty station", "mopping": "Vibrating mop pad 300ml", "height_mm": "105"}},
    {"name": "Roborock Q Revo", "tier": "benchmark", "base_price": 2999, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 9, "ad_spend_estimate": "High", "social_mentions": 1500,
     "usp": "DuoRoller brush + 5500Pa + self-cleaning + auto-empty + auto-refill", "warranty_months": 12, "asin": "B0DLB83628",
     "specs": {"suction_pa": "5500", "battery_minutes": "200", "dust_bin_ml": "350", "mapping_type": "LiDAR + Reactive AI",
               "auto_empty": "Yes - 4-in-1 dock", "mopping": "VibraRise mop + auto-wash + auto-dry", "height_mm": "96"}},
    {"name": "iRobot Roomba Combo j9+", "tier": "potential", "base_price": 3299, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 680,
     "usp": "Premium self-emptying + PrecisionVision + Whole-Home clean", "warranty_months": 12, "asin": "",
     "specs": {"suction_pa": "2500", "battery_minutes": "120", "dust_bin_ml": "300",
               "mapping_type": "iAdapt 3.0 + PrecisionVision", "auto_empty": "Yes - Clean Base auto-empty",
               "mopping": "Retractable mop + clean/disconnect map", "height_mm": "112"}},
]

CAMERA_PRODUCTS = [
    {"name": "eufy SoloCam S340", "tier": "core", "base_price": 799, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 750,
     "usp": "Solar-powered + 4K + AI person/vehicle/pet detection + 8GB storage", "warranty_months": 12, "asin": "B0CF8R2P24",
     "specs": {"camera_resolution": "4K (3840x2160)", "field_of_view": "160° diagonal",
               "camera_battery_type": "Built-in solar panel + rechargeable", "camera_storage": "8GB local (no subscription)",
               "night_vision": "Starlight color night vision", "ai_detection": "Person + Vehicle + Pet + Package",
               "camera_waterproof_rating": "IP67"}},
    {"name": "Ring Stick Up Cam Pro", "tier": "benchmark", "base_price": 699, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "High", "social_mentions": 2100,
     "usp": "1080p + dual-band WiFi + Audio+ noise cancellation + Ring ecosystem", "warranty_months": 12, "asin": "",
     "specs": {"camera_resolution": "1080p HD (1920x1080)", "field_of_view": "140° horizontal",
               "camera_battery_type": "Quick-release battery pack / wired",
               "camera_storage": "Ring Protect subscription required", "night_vision": "Color night vision",
               "ai_detection": "Person detection + Bird's Eye View", "camera_waterproof_rating": "IPX5"}},
    {"name": "EZVIZ C8W Pro", "tier": "potential", "base_price": 399, "rating": 0, "review_count": 0,
     "seller_type": "Third Party", "listing_quality_score": 6, "ad_spend_estimate": "Low", "social_mentions": 480,
     "usp": "4K + dual-light night vision + AI + 360° pan/tilt + local storage", "warranty_months": 6, "asin": "",
     "specs": {"camera_resolution": "4K (3840x2160)", "field_of_view": "360° pan + 90° tilt",
               "camera_battery_type": "Wired power (DC 12V)", "camera_storage": "MicroSD up to 256GB + cloud",
               "night_vision": "Dual-light (IR + spotlight) color night vision",
               "ai_detection": "Person + Vehicle + Animal + Motion", "camera_waterproof_rating": "IP67"}},
    {"name": "Xiaomi CW400", "tier": "benchmark", "base_price": 299, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 3400,
     "usp": "Best value 4K + pan/tilt + AI + dual-light + MicroSD", "warranty_months": 6, "asin": "B0CPVHK5DW",
     "specs": {"camera_resolution": "4K (3840x2160)", "field_of_view": "360° pan + 106° tilt",
               "camera_battery_type": "Wired (Type-C 5V/2A)", "camera_storage": "MicroSD up to 256GB",
               "night_vision": "Dual-light color night vision", "ai_detection": "Person + Baby Cry + Glass Break",
               "camera_waterproof_rating": "IP65"}},
]

PROJECTOR_PRODUCTS = [
    {"name": "Nebula Mars 3", "tier": "core", "base_price": 2499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 580,
     "usp": "1080p native + 500 ANSI + Android TV 11 + built-in battery 3h", "warranty_months": 12, "asin": "B0CKHL1VMM",
     "specs": {"lumens": "500", "proj_resolution": "1080p Full HD (1920x1080)", "contrast_ratio": "1000:1",
               "proj_battery_hours": "3", "projection_size": "30-150\"", "proj_connectivity": "WiFi 6 + BT 5.2 + HDMI + USB",
               "speakers_w": "20", "weight_kg": "2.1"}},
    {"name": "Xiaomi Smart Projector 2", "tier": "benchmark", "base_price": 2199, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 780,
     "usp": "1080p + 500 ANSI + MIUI TV + auto focus + keystone correction", "warranty_months": 6, "asin": "B09PL88873",
     "specs": {"lumens": "500", "proj_resolution": "1080p Full HD (1920x1080)", "contrast_ratio": "500:1",
               "proj_battery_hours": "2", "projection_size": "40-200\"", "proj_connectivity": "WiFi 5 + BT 5.0 + HDMI + USB",
               "speakers_w": "10", "weight_kg": "2.5"}},
    {"name": "Samsung Freestyle", "tier": "benchmark", "base_price": 3499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 430,
     "usp": "1080p + 550 ANSI + Smart TV + portable + 180° auto-keystone + Gaming Hub", "warranty_months": 12, "asin": "B0CJM3MFQR",
     "specs": {"lumens": "550", "proj_resolution": "1080p Full HD (1920x1080)", "contrast_ratio": "100000:1",
               "proj_battery_hours": "2", "projection_size": "30-120\"", "proj_connectivity": "WiFi 5 + BT 5.2 + HDMI + USB-C",
               "speakers_w": "5", "weight_kg": "0.83"}},
    {"name": "JMGO N1 Ultra", "tier": "potential", "base_price": 3999, "rating": 0, "review_count": 0,
     "seller_type": "Third Party", "listing_quality_score": 8, "ad_spend_estimate": "Low", "social_mentions": 320,
     "usp": "4K UHD + 2200 ANSI + 3D + MEMC + auto + built-in gimbal", "warranty_months": 12, "asin": "B0BZ8JVWT3",
     "specs": {"lumens": "2200", "proj_resolution": "4K UHD (3840x2160)", "contrast_ratio": "1600:1",
               "proj_battery_hours": "1.5", "projection_size": "40-180\"", "proj_connectivity": "WiFi 6 + BT 5.2 + HDMI 2.1 + USB",
               "speakers_w": "20", "weight_kg": "4.0"}},
]

POWERSTATION_PRODUCTS = [
    {"name": "Anker SOLIX C1000", "tier": "core", "base_price": 4999, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "High", "social_mentions": 420,
     "usp": "1056Wh + 1800W AC + InfiniPower + 5yr warranty + 1h 80% charge", "warranty_months": 60, "asin": "B0C5C89QKZ",
     "specs": {"capacity_wh": "1056", "ac_output_w": "1800", "ac_ports": "3", "ps_usbc_ports": "2", "usbc_output_w": "100",
               "solar_input_w": "600", "ps_weight_kg": "12.7", "charging_time_h": "1.0"}},
    {"name": "EcoFlow Delta 2", "tier": "benchmark", "base_price": 5499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 8, "ad_spend_estimate": "High", "social_mentions": 980,
     "usp": "1024Wh + 1800W + X-Boost 2400W + 50min 80% + expandable to 3040Wh", "warranty_months": 24, "asin": "B0F2N8M1Q6",
     "specs": {"capacity_wh": "1024", "ac_output_w": "1800", "ac_ports": "4", "ps_usbc_ports": "2", "usbc_output_w": "100",
               "solar_input_w": "500", "ps_weight_kg": "12.0", "charging_time_h": "0.83"}},
    {"name": "Jackery Explorer 1000", "tier": "benchmark", "base_price": 4499, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Medium", "social_mentions": 720,
     "usp": "1002Wh + 1000W + pure sine wave + pass-through charging", "warranty_months": 24, "asin": "",
     "specs": {"capacity_wh": "1002", "ac_output_w": "1000", "ac_ports": "2", "ps_usbc_ports": "2", "usbc_output_w": "60",
               "solar_input_w": "200", "ps_weight_kg": "13.1", "charging_time_h": "2.5"}},
    {"name": "Bluetti AC200MAX", "tier": "potential", "base_price": 5999, "rating": 0, "review_count": 0,
     "seller_type": "Brand Flagship", "listing_quality_score": 7, "ad_spend_estimate": "Low", "social_mentions": 350,
     "usp": "2048Wh + 2200W + expandable to 8192Wh + LiFePO4 + 6 AC ports", "warranty_months": 24, "asin": "",
     "specs": {"capacity_wh": "2048", "ac_output_w": "2200", "ac_ports": "6", "ps_usbc_ports": "2", "usbc_output_w": "100",
               "solar_input_w": "900", "ps_weight_kg": "28.2", "charging_time_h": "3.5"}},
]

# ─── Category Registry ───
CATEGORY_CATALOG = {
    "phone": {
        "spec_cols": ["processor", "ram", "storage", "camera", "screen", "battery", "os", "weight", "waterproof", "release"],
        "products": PHONE_PRODUCTS,
    },
    "earphone": {
        "spec_cols": ["battery_hours", "anc_type", "water_resistance", "weight_g", "connection", "target_user", "seller", "release_date"],
        "products": EARPHONE_PRODUCTS,
    },
    "charger": {
        "spec_cols": ["wattage", "ports", "gan_tech", "cable_included", "safety_features", "charger_weight_g"],
        "products": CHARGER_PRODUCTS,
    },
    "powerbank": {
        "spec_cols": ["capacity_mah", "power_output_w", "pb_ports", "fast_charge_protocol", "battery_type", "pb_weight_g", "passthrough"],
        "products": POWERBANK_PRODUCTS,
    },
    "speaker": {
        "spec_cols": ["speaker_power_output_w", "frequency_range", "speaker_battery_hours", "speaker_waterproof", "speaker_connectivity", "drivers_config", "speaker_weight_g"],
        "products": SPEAKER_PRODUCTS,
    },
    "vacuum": {
        "spec_cols": ["suction_pa", "battery_minutes", "dust_bin_ml", "mapping_type", "auto_empty", "mopping", "height_mm"],
        "products": VACUUM_PRODUCTS,
    },
    "camera": {
        "spec_cols": ["camera_resolution", "field_of_view", "camera_battery_type", "camera_storage", "night_vision", "ai_detection", "camera_waterproof_rating"],
        "products": CAMERA_PRODUCTS,
    },
    "projector": {
        "spec_cols": ["lumens", "proj_resolution", "contrast_ratio", "proj_battery_hours", "projection_size", "proj_connectivity", "speakers_w", "weight_kg"],
        "products": PROJECTOR_PRODUCTS,
    },
    "powerstation": {
        "spec_cols": ["capacity_wh", "ac_output_w", "ac_ports", "ps_usbc_ports", "usbc_output_w", "solar_input_w", "ps_weight_kg", "charging_time_h"],
        "products": POWERSTATION_PRODUCTS,
    },
}

def get_all_products():
    """Return flat list of all products across categories."""
    result = []
    for cat, info in CATEGORY_CATALOG.items():
        for p in info["products"]:
            result.append((cat, p))
    return result

def get_products_without_asins():
    """Return products that still need ASIN discovery."""
    missing = []
    for cat, info in CATEGORY_CATALOG.items():
        for p in info["products"]:
            if not p.get("asin"):
                missing.append((cat, p["name"]))
    return missing
