"""
Generate all category data for GCC Competitive Analysis Platform
Covers: earphone, phone, charger, powerbank, speaker, vacuum, camera, projector, powerstation
"""
import csv, os, io
from datetime import datetime, timedelta
import random
import numpy as np

random.seed(42)
np.random.seed(42)

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
os.makedirs(DATA_DIR, exist_ok=True)

# ─── Product definitions ───
# Each product: (name, tier, base_price, rating, review_count, seller_type, listing_quality, ad_spend, social_mentions, usp, warranty_months, specs_dict)
# specs_dict holds category-specific columns

PHONE_SPECS = [
    ("Samsung Galaxy S24 Ultra", "core", 4299, 4.5, 2450, "Brand Flagship", 8, "Medium", 972,
     "Built-in S Pen + Galaxy AI features", 12,
     {"processor":"Snapdragon 8 Gen 3","ram":"12 GB","storage":"512 GB","camera":"200 MP + 50 MP + 12 MP",
      "screen":"6.8\" QHD+ 120Hz","battery":"5000 mAh","os":"Android 14 / One UI 6.1","weight":"232 g","waterproof":"IP68","release":"2024-01"}),
    ("iPhone 15 Pro Max", "benchmark", 5099, 4.6, 3800, "Brand Flagship", 9, "High", 1489,
     "A17 Pro chip + Pro camera system + iOS ecosystem", 24,
     {"processor":"A17 Pro","ram":"8 GB","storage":"256 GB","camera":"48 MP + 12 MP + 12 MP",
      "screen":"6.7\" OLED 120Hz","battery":"4422 mAh","os":"iOS 17","weight":"221 g","waterproof":"IP68","release":"2023-09"}),
    ("Google Pixel 8 Pro", "potential", 3599, 4.3, 1280, "Authorized Reseller", 5, "Low", 200,
     "Google AI photography + 7-year OS updates", 12,
     {"processor":"Google Tensor G3","ram":"12 GB","storage":"128 GB","camera":"50 MP + 48 MP + 48 MP",
      "screen":"6.7\" LTPO 120Hz","battery":"5050 mAh","os":"Android 14","weight":"213 g","waterproof":"IP68","release":"2023-10"}),
    ("OnePlus 12", "core", 2999, 4.2, 890, "Authorized Reseller", 7, "Medium", 467,
     "Flagship killer pricing + 100W fast charging", 12,
     {"processor":"Snapdragon 8 Gen 3","ram":"16 GB","storage":"256 GB","camera":"50 MP + 48 MP + 64 MP",
      "screen":"6.82\" QHD+ 120Hz","battery":"5400 mAh","os":"Android 14 / OxygenOS 14","weight":"220 g","waterproof":"IP65","release":"2023-12"}),
]

EARPHONE_SPECS = [
    ("Anker Soundcore Liberty 4 NC", "core", 399, 4.3, 5670, "Brand Flagship", 7, "Medium", 680,
     "Best mid-range ANC + customizable EQ + HearID", 12,
     {"battery_hours":"10","anc_type":"自适应降噪","water_resistance":"IPX4","weight_g":"48","connection":"Bluetooth 5.3","target_user":"性价比品质用户","seller":"AnkerDirect","release_date":"2023-08"}),
    ("Apple AirPods Pro 2", "benchmark", 829, 4.5, 12345, "Brand Flagship", 8, "High", 1660,
     "Seamless Apple ecosystem + best-in-class ANC", 24,
     {"battery_hours":"30","anc_type":"自适应降噪","water_resistance":"IPX4","weight_g":"47","connection":"Bluetooth 5.3","target_user":"苹果生态用户","seller":"Amazon AE","release_date":"2022-09"}),
    ("Samsung Galaxy Buds2 Pro", "core", 499, 4.2, 8210, "Brand Flagship", 8, "High", 320,
     "Hi-Fi audio + Samsung ecosystem integration", 12,
     {"battery_hours":"29","anc_type":"智能降噪","water_resistance":"IPX7","weight_g":"47","connection":"Bluetooth 5.3","target_user":"安卓旗舰用户","seller":"Samsung KSA","release_date":"2022-08"}),
    ("Sony WH-1000XM5", "benchmark", 1499, 4.7, 5678, "Brand Flagship", 8, "High", 921,
     "Industry-leading noise cancellation + 40h battery", 24,
     {"battery_hours":"40","anc_type":"旗舰级降噪","water_resistance":"无","weight_g":"250","connection":"Bluetooth 5.2","target_user":"音质发烧友","seller":"Sony ME","release_date":"2022-05"}),
    ("Anker Soundcore Life P3", "potential", 199, 4.0, 3456, "Third Party", 6, "Low", 252,
     "Best value ANC + customizable EQ", 12,
     {"battery_hours":"35","anc_type":"混合降噪","water_resistance":"IPX5","weight_g":"45","connection":"Bluetooth 5.2","target_user":"性价比用户","seller":"AnkerDirect","release_date":"2021-10"}),
]

CHARGER_SPECS = [
    ("Anker GaNPrime 737", "core", 349, 4.6, 8230, "Brand Flagship", 8, "High", 1250,
     "140W GaN II total output + universal laptop/phone/tablet charging", 18,
     {"wattage":"140","ports":"2 USB-C + 1 USB-A","gan_tech":"GaN II","cable_included":"240W USB-C cable","safety_features":"ActiveShield 2.0, surge protection, temperature control","charger_weight_g":"282"}),
    ("Samsung 65W Trio", "benchmark", 299, 4.3, 5420, "Brand Flagship", 7, "Medium", 780,
     "Super Fast Charging 2.0 + Samsung ecosystem compatibility", 12,
     {"wattage":"65","ports":"2 USB-C + 1 USB-A","gan_tech":"GaN","cable_included":"Cable not included","safety_features":"Overheat protection, PSE certified","charger_weight_g":"195"}),
    ("Belkin BoostCharge Pro", "benchmark", 379, 4.4, 4210, "Brand Flagship", 8, "Medium", 620,
     "Apple certified + premium GaN design + 3-port fast charging", 24,
     {"wattage":"108","ports":"2 USB-C","gan_tech":"GaN","cable_included":"USB-C cable included","safety_features":"Apple MFi certified, overcurrent protection, fireproof casing","charger_weight_g":"230"}),
    ("Ugreen Nexode 100W", "potential", 199, 4.1, 9870, "Third Party", 6, "Low", 1100,
     "Best price-performance GaN charger + 4-port total 100W", 12,
     {"wattage":"100","ports":"2 USB-C + 2 USB-A","gan_tech":"GaN","cable_included":"100W USB-C cable included","safety_features":"Overvoltage protection, temperature control, fire-resistant shell","charger_weight_g":"215"}),
]

POWERBANK_SPECS = [
    ("Anker PowerCore 737", "core", 449, 4.5, 11200, "Brand Flagship", 8, "High", 1480,
     "140W total output + 24K mAh + digital display + laptop charging", 18,
     {"capacity_mah":"24000","power_output_w":"140","pb_ports":"2 USB-C + 1 USB-A","fast_charge_protocol":"PD 3.1 + QC 4+","battery_type":"Li-Ion","pb_weight_g":"652","passthrough":"Yes - charge power bank while charging devices"}),
    ("Xiaomi 20000mAh", "benchmark", 179, 4.2, 18500, "Brand Flagship", 7, "Medium", 2100,
     "Best value 20K + 50W dual direction fast charge + compact design", 6,
     {"capacity_mah":"20000","power_output_w":"50","pb_ports":"2 USB-C + 1 USB-A","fast_charge_protocol":"PD 3.0 + QC 3.0","battery_type":"Li-Polymer","pb_weight_g":"432","passthrough":"No"}),
    ("Samsung 10000mAh", "benchmark", 229, 4.3, 6780, "Brand Flagship", 8, "Medium", 890,
     "Samsung official + 25W super fast charging + wireless charging pad", 12,
     {"capacity_mah":"10000","power_output_w":"25","pb_ports":"1 USB-C + 1 USB-A","fast_charge_protocol":"Samsung Super Fast Charging + PD","battery_type":"Li-Ion","pb_weight_g":"238","passthrough":"No"}),
    ("Ugreen 145W Power Bank", "potential", 329, 4.1, 4530, "Third Party", 6, "Low", 580,
     "145W max output + 20K mAh + digital display + affordable", 12,
     {"capacity_mah":"20000","power_output_w":"145","pb_ports":"2 USB-C + 1 USB-A","fast_charge_protocol":"PD 3.1 + QC 4+","battery_type":"Li-Ion","pb_weight_g":"560","passthrough":"Yes"}),
]

SPEAKER_SPECS = [
    ("Anker Soundcore Motion X600", "core", 549, 4.4, 6780, "Brand Flagship", 8, "High", 1050,
     "Spatial audio + 50W stereo + IPX7 + Hi-Res certified", 18,
     {"speaker_power_output_w":"50","frequency_range":"50Hz-40kHz","speaker_battery_hours":"12","speaker_waterproof":"IPX7","speaker_connectivity":"Bluetooth 5.3 + AUX + USB-C audio","drivers_config":"4 drivers + 2 passive radiators","speaker_weight_g":"2100"}),
    ("JBL Charge 5", "benchmark", 649, 4.6, 15200, "Brand Flagship", 8, "High", 2100,
     "JBL Original Pro Sound + 20h battery + IP67 + PartyBoost", 12,
     {"speaker_power_output_w":"40","frequency_range":"60Hz-20kHz","speaker_battery_hours":"20","speaker_waterproof":"IP67","speaker_connectivity":"Bluetooth 5.1 + AUX","drivers_config":"1 woofer + 1 tweeter + 2 passive radiators","speaker_weight_g":"2100"}),
    ("Sony SRS-XG300", "benchmark", 799, 4.5, 4320, "Brand Flagship", 8, "Medium", 780,
     "X-Balanced speaker + 25h battery + IP67 + Mega Bass", 12,
     {"speaker_power_output_w":"30","frequency_range":"20Hz-20kHz","speaker_battery_hours":"25","speaker_waterproof":"IP67","speaker_connectivity":"Bluetooth 5.2 + NFC + AUX","drivers_config":"X-Balanced speaker + dual passive radiators","speaker_weight_g":"2800"}),
    ("Marshall Emberton III", "potential", 549, 4.3, 3210, "Brand Flagship", 7, "Low", 560,
     "Signature Marshall design + True Stereophonic + 30h + IP67", 24,
     {"speaker_power_output_w":"20","frequency_range":"60Hz-20kHz","speaker_battery_hours":"30","speaker_waterproof":"IP67","speaker_connectivity":"Bluetooth 5.3 + AUX","drivers_config":"2 x 2\" full range + 2 passive radiators","speaker_weight_g":"1500"}),
]

VACUUM_SPECS = [
    ("eufy RoboVac X9 Pro", "core", 2499, 4.4, 5630, "Brand Flagship", 7, "High", 890,
     "iPath Laser Navigation + 5,000Pa + auto-empty + self-cleaning mop", 12,
     {"suction_pa":"5000","battery_minutes":"180","dust_bin_ml":"400","mapping_type":"LiDAR Laser Navigation","auto_empty":"Yes - 3L auto-empty station","mopping":"Self-cleaning mop + water tank 250ml","height_mm":"97"}),
    ("Xiaomi Robot Vacuum X20", "benchmark", 2199, 4.3, 8900, "Brand Flagship", 7, "Medium", 1200,
     "LDS navigation + 4,000Pa + 3D obstacle avoidance + auto-empty", 6,
     {"suction_pa":"4000","battery_minutes":"150","dust_bin_ml":"350","mapping_type":"LDS Laser + 3D CrossAI","auto_empty":"Yes - 2.5L auto-empty station","mopping":"Vibrating mop pad 300ml","height_mm":"105"}),
    ("Roborock Q Revo", "benchmark", 2999, 4.6, 7200, "Brand Flagship", 9, "High", 1500,
     "DuoRoller brush + 5,500Pa + self-cleaning + auto-empty + auto-refill", 12,
     {"suction_pa":"5500","battery_minutes":"200","dust_bin_ml":"350","mapping_type":"LiDAR + Reactive AI","auto_empty":"Yes - 4-in-1 dock","mopping":"VibraRise mop + auto-wash + auto-dry","height_mm":"96"}),
    ("iRobot Roomba Combo j9+", "potential", 3299, 4.2, 4500, "Brand Flagship", 7, "Medium", 680,
     "Premium self-emptying + PrecisionVision + Whole-Home clean", 12,
     {"suction_pa":"2500","battery_minutes":"120","dust_bin_ml":"300","mapping_type":"iAdapt 3.0 + PrecisionVision","auto_empty":"Yes - Clean Base auto-empty","mopping":"Retractable mop + clean/disconnect map","height_mm":"112"}),
]

CAMERA_SPECS = [
    ("eufy SoloCam S340", "core", 799, 4.3, 4200, "Brand Flagship", 7, "Medium", 750,
     "Solar-powered + 4K + AI person/vehicle/pet detection + 8GB storage", 12,
     {"camera_resolution":"4K (3840x2160)","field_of_view":"160° diagonal","camera_battery_type":"Built-in solar panel + rechargeable","camera_storage":"8GB local (no subscription)","night_vision":"Starlight color night vision","ai_detection":"Person + Vehicle + Pet + Package","camera_waterproof_rating":"IP67"}),
    ("Ring Stick Up Cam Pro", "benchmark", 699, 4.1, 8900, "Brand Flagship", 7, "High", 2100,
     "1080p + dual-band WiFi + Audio+ noise cancellation + Ring ecosystem", 12,
     {"camera_resolution":"1080p HD (1920x1080)","field_of_view":"140° horizontal","camera_battery_type":"Quick-release battery pack / wired","camera_storage":"Ring Protect subscription required","night_vision":"Color night vision","ai_detection":"Person detection + Bird's Eye View","camera_waterproof_rating":"IPX5"}),
    ("EZVIZ C8W Pro", "potential", 399, 4.0, 5600, "Third Party", 6, "Low", 480,
     "4K + dual-light night vision + AI + 360° pan/tilt + local storage", 6,
     {"camera_resolution":"4K (3840x2160)","field_of_view":"360° pan + 90° tilt","camera_battery_type":"Wired power (DC 12V)","camera_storage":"MicroSD up to 256GB + cloud","night_vision":"Dual-light (IR + spotlight) color night vision","ai_detection":"Person + Vehicle + Animal + Motion","camera_waterproof_rating":"IP67"}),
    ("Xiaomi CW400", "benchmark", 299, 4.2, 12300, "Brand Flagship", 7, "Medium", 3400,
     "Best value 4K + pan/tilt + AI + dual-light + MicroSD", 6,
     {"camera_resolution":"4K (3840x2160)","field_of_view":"360° pan + 106° tilt","camera_battery_type":"Wired (Type-C 5V/2A)","camera_storage":"MicroSD up to 256GB","night_vision":"Dual-light color night vision","ai_detection":"Person + Baby Cry + Glass Break","camera_waterproof_rating":"IP65"}),
]

PROJECTOR_SPECS = [
    ("Nebula Mars 3", "core", 2499, 4.3, 3210, "Brand Flagship", 7, "Medium", 580,
     "1080p native + 500 ANSI + Android TV 11 + built-in battery 3h", 12,
     {"lumens":"500","proj_resolution":"1080p Full HD (1920x1080)","contrast_ratio":"1000:1","proj_battery_hours":"3","projection_size":"30-150\"","proj_connectivity":"WiFi 6 + BT 5.2 + HDMI + USB","speakers_w":"20","weight_kg":"2.1"}),
    ("Xiaomi Smart Projector 2", "benchmark", 2199, 4.2, 4500, "Brand Flagship", 7, "Medium", 780,
     "1080p + 500 ANSI + MIUI TV + auto focus + keystone correction", 6,
     {"lumens":"500","proj_resolution":"1080p Full HD (1920x1080)","contrast_ratio":"500:1","proj_battery_hours":"2","projection_size":"40-200\"","proj_connectivity":"WiFi 5 + BT 5.0 + HDMI + USB","speakers_w":"10","weight_kg":"2.5"}),
    ("Samsung Freestyle", "benchmark", 3499, 4.4, 2800, "Brand Flagship", 8, "High", 430,
     "1080p + 550 ANSI + Smart TV + portable + 180° auto-keystone + Gaming Hub", 12,
     {"lumens":"550","proj_resolution":"1080p Full HD (1920x1080)","contrast_ratio":"100000:1","proj_battery_hours":"2","projection_size":"30-120\"","proj_connectivity":"WiFi 5 + BT 5.2 + HDMI + USB-C","speakers_w":"5","weight_kg":"0.83"}),
    ("JMGO N1 Ultra", "potential", 3999, 4.5, 1800, "Third Party", 8, "Low", 320,
     "4K UHD + 2,200 ANSI + 3D + MEMC + auto + built-in gimbal", 12,
     {"lumens":"2200","proj_resolution":"4K UHD (3840x2160)","contrast_ratio":"1600:1","proj_battery_hours":"1.5","projection_size":"40-180\"","proj_connectivity":"WiFi 6 + BT 5.2 + HDMI 2.1 + USB","speakers_w":"20","weight_kg":"4.0"}),
]

POWERSTATION_SPECS = [
    ("Anker SOLIX C1000", "core", 4999, 4.4, 2100, "Brand Flagship", 7, "High", 420,
     "1,056Wh + 1,800W AC + InfiniPower + 5yr warranty + 1h 80% charge", 60,
     {"capacity_wh":"1056","ac_output_w":"1800","ac_ports":"3","ps_usbc_ports":"2","usbc_output_w":"100","solar_input_w":"600","ps_weight_kg":"12.7","charging_time_h":"1.0"}),
    ("EcoFlow Delta 2", "benchmark", 5499, 4.5, 5600, "Brand Flagship", 8, "High", 980,
     "1,024Wh + 1,800W + X-Boost 2,400W + 50min 80% + expandable to 3,040Wh", 24,
     {"capacity_wh":"1024","ac_output_w":"1800","ac_ports":"4","ps_usbc_ports":"2","usbc_output_w":"100","solar_input_w":"500","ps_weight_kg":"12.0","charging_time_h":"0.83"}),
    ("Jackery Explorer 1000", "benchmark", 4499, 4.3, 4800, "Brand Flagship", 7, "Medium", 720,
     "1,002Wh + 1,000W + pure sine wave + pass-through charging", 24,
     {"capacity_wh":"1002","ac_output_w":"1000","ac_ports":"2","ps_usbc_ports":"2","usbc_output_w":"60","solar_input_w":"200","ps_weight_kg":"13.1","charging_time_h":"2.5"}),
    ("Bluetti AC200MAX", "potential", 5999, 4.4, 1800, "Brand Flagship", 7, "Low", 350,
     "2,048Wh + 2,200W + expandable to 8,192Wh + LiFePO4 + 6 AC ports + 15 outputs", 24,
     {"capacity_wh":"2048","ac_output_w":"2200","ac_ports":"6","ps_usbc_ports":"2","usbc_output_w":"100","solar_input_w":"900","ps_weight_kg":"28.2","charging_time_h":"3.5"}),
]

# ─── 品类配置 ───
CATEGORIES = {
    "phone": {
        "spec_cols": ["processor","ram","storage","camera","screen","battery","os","weight","waterproof","release"],
        "products": PHONE_SPECS
    },
    "earphone": {
        "spec_cols": ["battery_hours","anc_type","water_resistance","weight_g","connection","target_user","seller","release_date"],
        "products": EARPHONE_SPECS
    },
    "charger": {
        "spec_cols": ["wattage","ports","gan_tech","cable_included","safety_features","charger_weight_g"],
        "products": CHARGER_SPECS
    },
    "powerbank": {
        "spec_cols": ["capacity_mah","power_output_w","pb_ports","fast_charge_protocol","battery_type","pb_weight_g","passthrough"],
        "products": POWERBANK_SPECS
    },
    "speaker": {
        "spec_cols": ["speaker_power_output_w","frequency_range","speaker_battery_hours","speaker_waterproof","speaker_connectivity","drivers_config","speaker_weight_g"],
        "products": SPEAKER_SPECS
    },
    "vacuum": {
        "spec_cols": ["suction_pa","battery_minutes","dust_bin_ml","mapping_type","auto_empty","mopping","height_mm"],
        "products": VACUUM_SPECS
    },
    "camera": {
        "spec_cols": ["camera_resolution","field_of_view","camera_battery_type","camera_storage","night_vision","ai_detection","camera_waterproof_rating"],
        "products": CAMERA_SPECS
    },
    "projector": {
        "spec_cols": ["lumens","proj_resolution","contrast_ratio","proj_battery_hours","projection_size","proj_connectivity","speakers_w","weight_kg"],
        "products": PROJECTOR_SPECS
    },
    "powerstation": {
        "spec_cols": ["capacity_wh","ac_output_w","ac_ports","ps_usbc_ports","usbc_output_w","solar_input_w","ps_weight_kg","charging_time_h"],
        "products": POWERSTATION_SPECS
    },
}

BASE_INFO_COLS = [
    "product_name", "rating", "review_count"
] + [
    # common extended columns (after category-specific cols)
]
COMMON_EXTRA_COLS = ["seller_type","listing_quality_score","ad_spend_estimate","social_mentions","usp","warranty_months"]

def product_image_url(product_name):
    """Generate a placeholder image URL"""
    safe = product_name.replace(" ", "_").lower()
    return f"https://placehold.co/400x400/2E9E6B/white?text={safe[:20]}"

def generate_competitor_data(product_name, base_price, days=90):
    """Generate 90 days of price/competitor data"""
    rng = random.Random(product_name + str(base_price))
    rows = []
    start = datetime(2025, 4, 15)
    price = base_price
    for i in range(days):
        d = start + timedelta(days=i)
        # Random walk with mean reversion
        volatility = base_price * 0.02
        change = rng.gauss(0, volatility)
        price += change
        # Occasional promo events
        if rng.random() < 0.08:
            price *= (1 - rng.uniform(0.05, 0.2))
        price = max(price, base_price * 0.45)
        price = min(price, base_price * 1.25)
        discount = max(0, round((1 - price/base_price) * 100, 1))
        est_sales = rng.randint(15, 120)
        rev_growth = rng.randint(-5, 20)
        conv = round(rng.uniform(0.02, 0.07), 3)
        bsr = rng.randint(1, 100)
        rows.append({
            "product_name": product_name,
            "price": round(price),
            "discount": discount,
            "date": d.strftime("%Y-%m-%d"),
            "estimated_sales": est_sales,
            "review_growth": rev_growth,
            "conversion_rate": conv,
            "bsr_rank": bsr,
        })
    return rows

def generate_reviews(product_name, count=20):
    """Generate mock reviews"""
    rng = random.Random(product_name + "_reviews")
    positive_templates = [
        "Great product, highly recommended!",
        "Excellent quality and value for money.",
        "Love the design, very comfortable to use.",
        "Works perfectly, fast delivery too.",
        "Best purchase this year, worth every penny.",
        "Amazing features, surpassed my expectations.",
        "Good build quality, feels premium.",
        "Very satisfied with the performance.",
        "Convenient and easy to use daily.",
        "Solid product, would buy again.",
    ]
    negative_templates = [
        "Not as good as expected, disappointed.",
        "Battery life could be much better.",
        "Connectivity issues, keeps disconnecting.",
        "Overpriced for what you get.",
        "Build quality concerns after 3 months.",
        "Software bugs need fixing urgently.",
        "Too heavy/bulky for daily use.",
        "Customer support was unhelpful.",
        "Heating issues during extended use.",
        "Missing features that competitors offer.",
    ]
    neutral_templates = [
        "Decent product for the price point.",
        "Good but not great, average performance.",
        "Does the job, nothing special though.",
        "Acceptable quality considering the cost.",
        "Mixed experience - some pros, some cons.",
    ]
    reviews = []
    all_templates = positive_templates * 3 + negative_templates * 1 + neutral_templates * 2
    for _ in range(count):
        template = rng.choice(all_templates)
        reviews.append({
            "product_name": product_name,
            "reviews": template,
        })
    return reviews

def generate_sentiment(product_name, weeks=13):
    """Generate 13 weeks of sentiment data"""
    rng = random.Random(product_name + "_sentiment")
    pos_kw_map = {
        "Anker": "value for money, good quality, affordable, battery life, comfortable",
        "Apple": "premium feel, great sound, seamless, ecosystem, build quality",
        "Samsung": "ecosystem integration, display, fast charging, versatile",
        "Sony": "sound quality, noise cancellation, premium, battery life",
        "JBL": "bass, portable, durable, battery life, sound quality",
        "Xiaomi": "value for money, feature rich, good quality",
        "eufy": "battery life, solar, no subscription, easy setup",
        "EcoFlow": "fast charging, expandable, app control, reliable",
        "Roborock": "navigation, cleaning performance, app, mapping",
        "default": "great product, value for money, fast delivery, easy to use",
    }
    neg_kw_map = {
        "Anker": "build quality, connectivity, customer support, app issues",
        "Apple": "overpriced, software bugs, connectivity issues, battery drain",
        "Samsung": "bloatware, price drops, update delays, build quality",
        "Sony": "price, weight, bulky, app",
        "JBL": "pricing, weight, app, charging port",
        "Xiaomi": "build quality, privacy, customer support, ads",
        "eufy": "app reliability, detection accuracy, night vision, support",
        "default": "customer support, warranty, delivery time, app quality",
    }
    def get_kw(name, kw_map, default):
        for key, val in kw_map.items():
            if key.lower() in name.lower():
                return val
        return default
    pos_base = get_kw(product_name, pos_kw_map, pos_kw_map["default"])
    neg_base = get_kw(product_name, neg_kw_map, neg_kw_map["default"])
    rows = []
    start = datetime(2025, 4, 20)
    for i in range(weeks):
        d = start + timedelta(weeks=i)
        pos = round(rng.uniform(65, 88), 1)
        neg = round(rng.uniform(3, 18), 1)
        neu = round(100 - pos - neg, 1)
        if neu < 0:
            pos = 100 - neg
            neu = 0
        sample_count = rng.randint(50, 180)
        rows.append({
            "product_name": product_name,
            "date": d.strftime("%Y-%m-%d"),
            "positive_pct": pos,
            "neutral_pct": round(neu, 1),
            "negative_pct": round(neg, 1),
            "top_positive_keywords": pos_base,
            "top_negative_keywords": neg_base,
            "sample_review_count": sample_count,
        })
    return rows

def write_csv(filepath, fieldnames, rows):
    with open(filepath, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        w.writerows(rows)

def generate_category(cat_name, cat_config):
    spec_cols = cat_config["spec_cols"]
    products = cat_config["products"]

    # Write product_info.csv
    info_headers = ["product_name","rating","review_count"] + spec_cols + COMMON_EXTRA_COLS
    info_rows = []
    for p in products:
        row = {
            "product_name": p[0], "rating": p[2], "review_count": p[3],
            "seller_type": p[4], "listing_quality_score": p[5],
            "ad_spend_estimate": p[6], "social_mentions": p[7],
            "usp": p[8], "warranty_months": p[9],
        }
    for p in products:
        name, tier, base_price, rating, review_count, seller, lq, ad, social, usp, warranty, specs = p
        row = {
            "product_name": name, "rating": rating, "review_count": review_count,
            "seller_type": seller, "listing_quality_score": lq,
            "ad_spend_estimate": ad, "social_mentions": social,
            "usp": usp, "warranty_months": warranty,
            "base_price_aed": base_price, "tier": tier,
            "image_url": product_image_url(name),
        }
        for col in spec_cols:
            row[col] = specs.get(col, "")
        info_rows.append(row)

    info_headers = ["product_name","rating","review_count"] + spec_cols + ["base_price_aed","tier","image_url"] + COMMON_EXTRA_COLS
    info_path = os.path.join(DATA_DIR, f"{cat_name}_product_info.csv")
    write_csv(info_path, info_headers, info_rows)
    print(f"  ✓ {cat_name}_product_info.csv ({len(info_rows)} products)")

    # Write competitor_data.csv
    comp_headers = ["product_name","price","discount","date","estimated_sales","review_growth","conversion_rate","bsr_rank"]
    comp_rows = []
    for p in products:
        name = p[0]
        base_price = p[2]  # third element is base_price
        comp_rows.extend(generate_competitor_data(name, base_price, days=90))
    comp_path = os.path.join(DATA_DIR, f"{cat_name}_competitor_data.csv")
    write_csv(comp_path, comp_headers, comp_rows)
    print(f"  ✓ {cat_name}_competitor_data.csv ({len(comp_rows)} rows)")

    # Write reviews.csv
    rev_headers = ["product_name","reviews"]
    rev_rows = []
    for p in products:
        name = p[0]
        rev_rows.extend(generate_reviews(name, count=20))
    rev_path = os.path.join(DATA_DIR, f"{cat_name}_reviews.csv")
    write_csv(rev_path, rev_headers, rev_rows)
    print(f"  ✓ {cat_name}_reviews.csv ({len(rev_rows)} reviews)")

    # Write reviews_sentiment.csv
    sent_headers = ["product_name","date","positive_pct","neutral_pct","negative_pct","top_positive_keywords","top_negative_keywords","sample_review_count"]
    sent_rows = []
    for p in products:
        name = p[0]
        sent_rows.extend(generate_sentiment(name, weeks=13))
    sent_path = os.path.join(DATA_DIR, f"{cat_name}_reviews_sentiment.csv")
    write_csv(sent_path, sent_headers, sent_rows)
    print(f"  ✓ {cat_name}_reviews_sentiment.csv ({len(sent_rows)} weeks)")


def main():
    print("=== GCC 竞品分析平台 - 全品类数据生成 ===\n")
    for cat_name, cat_config in CATEGORIES.items():
        print(f"生成品类: {cat_name} ({len(cat_config['products'])} products)")
        generate_category(cat_name, cat_config)
        print()

    # Summary
    total_products = sum(len(c["products"]) for c in CATEGORIES.values())
    print(f"✅ 完成！共 {len(CATEGORIES)} 个品类, {total_products} 个产品")

if __name__ == "__main__":
    main()
