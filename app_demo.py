"""
Demo v2.1 — GCC 竞品分析平台 · 7 段式 + AI 策略
=================================================
大厂竞品分析框架：Benchmarking → Summary → Business → Product → VoC → Fit&Gap → Strategy → Appendix
三语支持: EN / AR / 中文 · AI 策略: Groq LLM + 用户需求输入
"""
import os
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime
from sklearn.preprocessing import MinMaxScaler
import json, groq

# ─── Safe secret getter for Render (no secrets.toml) ───
def _get_secret(key: str, default: str = "") -> str:
    """Try env var first, then st.secrets (which may fail without secrets.toml)."""
    val = os.environ.get(key)
    if val:
        return val
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default


from company_profiles import PARENT_COMPANY, get_parent_brand, get_company_profile
from company_analysis import (
    render_company_info, render_product_layout, render_technology,
    render_marketing_4p, render_user_analysis, render_business_model,
)

# ─── Brand list (used by sidebar + Tab 4) ───
ALL_BRANDS = ["Anker", "Apple", "Belkin", "Bluetti", "EcoFlow", "eufy",
              "EZVIZ", "Google", "iRobot", "Jackery", "JBL", "JMGO",
              "Marshall", "Nebula", "OnePlus", "Ring", "Roborock",
              "Samsung", "Sony", "Ugreen", "Xiaomi"]


def _extract_brand(name: str) -> str:
    """Extract brand prefix from product name."""
    for b in ALL_BRANDS:
        if name.lower().startswith(b.lower()):
            return b
    return ""


def _get_brands_for_products(product_names: list) -> dict:
    """Group products by parent company brand.
    Returns dict: {parent_company_name: [product_names]}
    """
    result = {}
    for prod in product_names:
        brand = _extract_brand(prod)
        if brand:
            parent = get_parent_brand(brand)
            if parent not in result:
                result[parent] = []
            result[parent].append(prod)
        else:
            # Ungrouped: use product name as key
            if prod not in result:
                result[prod] = []
            result[prod].append(prod)
    return result

st.set_page_config(page_title="GCC 竞品分析平台", page_icon="◇", layout="wide")

# ─── Language ───
if "lang" not in st.session_state:
    st.session_state.lang = "en"
lang = st.session_state.lang
if "ai_strategy" not in st.session_state:
    st.session_state.ai_strategy = None
if "search_activated" not in st.session_state:
    st.session_state.search_activated = False
    st.session_state._detected_category = None

L = {
    "title": {"en": "GCC Competitive Analysis Platform", "ar": "منصة تحليل المنافسين", "zh": "GCC 竞品分析平台"},
    "subtitle": {"en": "Consumer Electronics · Middle East Market · 6-Segment Framework", "ar": "الإلكترونيات الاستهلاكية · سوق الشرق الأوسط · إطار تحليل من 6 أقسام", "zh": "消费电子 · 中东市场 · 6段式分析框架"},
    "input": {"en": "Product Search", "ar": "بحث المنتج", "zh": "产品搜索"},
    "search": {"en": "Search & Classify", "ar": "بحث وتصنيف", "zh": "搜索并分类"},
    "core": {"en": "Core Competitors", "ar": "المنافسون الأساسيون", "zh": "核心竞品"},
    "benchmark": {"en": "Benchmark", "ar": "المعايير المرجعية", "zh": "标杆竞品"},
    "potential": {"en": "Potential", "ar": "المحتملون", "zh": "潜力竞品"},
    "market": {"en": "Target Market", "ar": "السوق المستهدف", "zh": "目标市场"},
    "analyze": {"en": "Start Full Analysis", "ar": "بدء التحليل الكامل", "zh": "开始全量分析"},
    "tab1": {"en": "Full Analysis (6-Segment)", "ar": "تحليل كامل (6 أقسام)", "zh": "综合分析（6段式）"},
    "tab2": {"en": "Custom Time", "ar": "وقت مخصص", "zh": "自定义时间"},
    "tab3": {"en": "AI Strategy", "ar": "استراتيجية AI", "zh": "AI 策略"},
    "sec1": {"en": "Summary & Key Insights", "ar": "ملخص ورؤى رئيسية", "zh": "摘要与关键洞察"},
    "sec2": {"en": "Business Insights", "ar": "رؤى الأعمال", "zh": "商业洞察"},
    "sec3": {"en": "Product & Capability Analysis", "ar": "تحليل المنتج والقدرات", "zh": "产品与能力分析"},
    "sec4": {"en": "Fit & Gap Analysis", "ar": "تحليل الفجوات", "zh": "差距与机会分析"},
    "sec5": {"en": "Strategic Recommendations", "ar": "التوصيات الاستراتيجية", "zh": "策略建议"},
    "sec6": {"en": "Appendix", "ar": "الملحق", "zh": "附录"},
    "waiting": {"en": "Select a category and products to begin.", "ar": "اختر فئة ومنتجات للبدء.", "zh": "请选择品类和产品开始分析。"},
    "date_range": {"en": "Select Date Range", "ar": "اختر النطاق الزمني", "zh": "选择日期范围"},
    "dim_selector": {"en": "Analysis Dimensions", "ar": "أبعاد التحليل", "zh": "分析维度"},
    "dim_price": {"en": "Price (AED)", "ar": "السعر (درهم)", "zh": "价格 (AED)"},
    "dim_discount": {"en": "Discount (%)", "ar": "الخصم (%)", "zh": "折扣率 (%)"},
    "dim_sales": {"en": "Estimated Sales", "ar": "المبيعات المقدرة", "zh": "估算销量"},
    "dim_reviews": {"en": "Review Growth", "ar": "نمو المراجعات", "zh": "评论增长"},
    "dim_conv": {"en": "Conversion Rate (%)", "ar": "معدل التحويل (%)", "zh": "转化率 (%)"},

    # Tab 4 labels
    "tab4": {"en": "Enterprise Deep Analysis", "ar": "تحليل المؤسسة العميق", "zh": "企业深度分析"},
    "company_sec1": {"en": "Company Information", "ar": "معلومات الشركة", "zh": "公司信息"},
    "company_sec2": {"en": "Product Layout & Planning", "ar": "تخطيط المنتج", "zh": "تخطيط المنتج"},
    "company_sec3": {"en": "Technology Analysis", "ar": "تحليل التكنولوجيا", "zh": "技术分析"},
    "company_sec4": {"en": "Marketing 4P", "ar": "التسويق 4P", "zh": "营销 4P 分析"},
    "company_sec5": {"en": "User Analysis", "ar": "تحليل المستخدم", "zh": "用户分析"},
    "company_sec6": {"en": "Business Model", "ar": "نموذج الأعمال", "zh": "商业模式分析"},
    "company_waiting": {"en": "Select products to view enterprise analysis.", "ar": "اختر المنتجات لعرض تحليل المؤسسة.", "zh": "请选择产品以查看企业深度分析。"},
    "company_ai_toggle": {"en": "Use AI analysis", "ar": "استخدام تحليل AI", "zh": "使用 AI 分析"},
    "brand_selector": {"en": "Select Brands", "ar": "اختر العلامات التجارية", "zh": "选择品牌"},
}

# ─── Language helper: T(en, zh, ar) ───
def T(en, zh, ar):
    if lang == "en": return en
    if lang == "zh": return zh
    return ar


TIER_COLORS = {"core": "#FF6B6B", "benchmark": "#4ECDC4", "potential": "#FFD93D"}
TIER_LABELS = {"core": "Core", "benchmark": "Benchmark", "potential": "Potential"}

# ─── Category keywords ───
CATEGORY_KEYWORDS = {
    "phone": ["phone", "smartphone", "galaxy", "iphone", "pixel", "oneplus", "手机", "هاتف"],
    "charger": ["charger", "gan", "power adapter", "charging brick", "充电器", "شاحن"],
    "powerbank": ["powerbank", "power bank", "portable charger", "powercore", "移动电源", "بنك طاقة"],
    "speaker": ["speaker", "motion x", "charge 5", "srs-xg", "emberton", "jbl charge", "音箱", "مكبر صوت"],
    "earphone": ["earphone", "headphone", "airpods", "buds pro", "wh-1000xm", "life p", "liberty", "耳机"],
    "vacuum": ["vacuum", "robovac", "robot vacuum", "roomba", "扫地机器人", "مكنسة"],
    "camera": ["camera", "solo cam", "cctv", "eufy cam", "stick up cam", "摄像头", "كاميرا"],
    "projector": ["projector", "nebula", "smart projector", "freestyle", "n1 ultra", "投影仪", "جهاز عرض"],
    "powerstation": ["powerstation", "power station", "solar generator", "solar generator", "ecoflow", "jackery", "bluetti", "储能", "محطة طاقة"],
}

CATEGORY_NEGATIVE_THEMES = {
    "earphone": "connectivity and noise cancellation",
    "phone": "camera and battery performance",
    "charger": "charging speed and heat generation",
    "powerbank": "capacity accuracy and weight",
    "speaker": "bass quality and battery life",
    "vacuum": "navigation accuracy and dust bin capacity",
    "camera": "night vision and motion detection",
    "projector": "brightness and fan noise",
    "powerstation": "charging speed and output stability",
}
CATEGORY_NEGATIVE_THEMES_ZH = {
    "earphone": "连接与降噪",
    "phone": "相机与续航",
    "charger": "充电速度与发热",
    "powerbank": "容量准确性与重量",
    "speaker": "低音表现与续航",
    "vacuum": "导航精度与尘盒容量",
    "camera": "夜视与移动侦测",
    "projector": "亮度与风扇噪音",
    "powerstation": "充电速度与输出稳定性",
}
CATEGORY_PROMOTION_ZH = {
    "earphone": "斋月",
    "phone": "White Friday",
    "charger": "返校季",
    "powerbank": "旅行旺季",
    "speaker": "户外节庆",
    "vacuum": "家居换季",
    "camera": "安防旺季",
    "projector": "家庭娱乐季",
    "powerstation": "露营旺季",
}

def detect_category(name):
    nl = name.lower()
    for cat, kws in CATEGORY_KEYWORDS.items():
        if any(kw in nl for kw in kws):
            return cat
    return None

def load_all():
    d = "data"
    cats = {}
    for f in os.listdir(d):
        if f.endswith("_competitor_data.csv"):
            cat = f.replace("_competitor_data.csv", "")
            comp = pd.read_csv(os.path.join(d, f), parse_dates=["date"])
            info = pd.read_csv(os.path.join(d, f.replace("_competitor_data", "_product_info")))
            rv = os.path.join(d, f.replace("_competitor_data", "_reviews"))
            reviews = pd.read_csv(rv) if os.path.exists(rv) else pd.DataFrame()
            sv = os.path.join(d, f.replace("_competitor_data", "_reviews_sentiment"))
            sentiment = pd.read_csv(sv, parse_dates=["date"]) if os.path.exists(sv) else pd.DataFrame()
            # Fix NaN in string columns
            if not sentiment.empty:
                for col in ["top_positive_keywords", "top_negative_keywords"]:
                    if col in sentiment.columns:
                        sentiment[col] = sentiment[col].fillna("")
            cats[cat] = {"comp": comp, "info": info, "reviews": reviews, "sentiment": sentiment}
    return cats

@st.cache_data(ttl=3600, show_spinner="Loading data...")
def _load_cached_data():
    d = "data"
    cats = {}
    for f in os.listdir(d):
        if f.endswith("_competitor_data.csv"):
            cat = f.replace("_competitor_data.csv", "")
            comp = pd.read_csv(os.path.join(d, f), parse_dates=["date"])
            info = pd.read_csv(os.path.join(d, f.replace("_competitor_data", "_product_info")))
            rv = os.path.join(d, f.replace("_competitor_data", "_reviews"))
            reviews = pd.read_csv(rv) if os.path.exists(rv) else pd.DataFrame()
            sv = os.path.join(d, f.replace("_competitor_data", "_reviews_sentiment"))
            sentiment = pd.read_csv(sv, parse_dates=["date"]) if os.path.exists(sv) else pd.DataFrame()
            if not sentiment.empty:
                for col in ["top_positive_keywords", "top_negative_keywords"]:
                    if col in sentiment.columns:
                        sentiment[col] = sentiment[col].fillna("")
            cats[cat] = {"comp": comp, "info": info, "reviews": reviews, "sentiment": sentiment}
    return cats

cats = _load_cached_data()

# ─── AI Strategy Generator ───
def generate_strategy(info_f, latest_f, comp_f, sentiment_f, detected_category, lang, user_prompt=""):
    """Build a data-driven prompt, call Groq, return parsed strategy JSON."""
    # ── Gather data ──
    product_names = " / ".join(info_f["product_name"].tolist())
    core_n = len(info_f[info_f["tier"] == "core"])
    bm_n = len(info_f[info_f["tier"] == "benchmark"])
    pt_n = len(info_f[info_f["tier"] == "potential"])
    avg_p = int(latest_f["price"].mean())
    min_p = int(latest_f["price"].min())
    max_p = int(latest_f["price"].max())
    avg_r = round(info_f["rating"].mean(), 1)
    max_r = info_f["rating"].max()
    min_r = info_f["rating"].min()
    total_rev = int(info_f["review_count"].sum())
    total_rev_s = f"{total_rev:,}"
    cr2_val = (info_f.nlargest(2, "review_count")["review_count"].sum() / info_f["review_count"].sum() * 100) if info_f["review_count"].sum() > 0 else 0
    avg_lq = round(info_f["listing_quality_score"].mean(), 1) if "listing_quality_score" in info_f.columns else 0
    avg_sent = round(sentiment_f["positive_pct"].mean(), 1) if not sentiment_f.empty else 0
    bsr_vals = comp_f["bsr_rank"].dropna() if "bsr_rank" in comp_f.columns else []
    bsr_min = int(bsr_vals.min()) if not bsr_vals.empty else "—"
    bsr_max = int(bsr_vals.max()) if not bsr_vals.empty else "—"

    # ── Product detail table ──
    prod_rows = []
    for _, r in info_f.iterrows():
        pv = int(latest_f[latest_f["product_name"] == r["product_name"]]["price"].values[0])
        prod_rows.append(f"- {r['product_name']} | Tier:{r['tier']} | AED {pv} | {r['rating']} | {int(r['review_count']):,} reviews | UPS:{r.get('usp','—')} | Seller:{r.get('seller_type','—')} | Warranty:{r.get('warranty_months','—')}m | Ad:{r.get('ad_spend_estimate','—')} | LQ:{r.get('listing_quality_score','—')}/10 | Social:{r.get('social_mentions','—')}")
    product_table = "\n".join(prod_rows)

    # ── SWOT ──
    best_rated = info_f.loc[info_f["rating"].idxmax(), "product_name"]
    cheapest = latest_f.loc[latest_f["price"].idxmin(), "product_name"]
    most_reviews = info_f.loc[info_f["review_count"].idxmax(), "product_name"]
    price_span = int(latest_f['price'].max() - latest_f['price'].min())
    s_text = f"{best_rated}: 最高评分({max_r}/5). {cheapest}: 最优价格AED {min_p}. {most_reviews}: 最多评论({int(info_f['review_count'].max()):,})."
    w_text = f"价格跨度AED {min_p}~{max_p}({price_span}AED). {info_f.loc[info_f['rating'].idxmin(), 'product_name']}: 最低评分({min_r}/5)."
    o_text = "阿拉伯语关键词优化、季节性促销(Ramadan/白五)、Noon.com渠道拓展、价格空白区间."
    t_text = "白五大促价格战、新品牌涌入Amazon.ae、评论增速快的竞品获得自然排名优势."

    # ── Keywords ──
    pos_kw = ""
    neg_kw = ""
    if not sentiment_f.empty:
        ls = sentiment_f.sort_values("date").groupby("product_name").last().reset_index()
        pos_kw = "; ".join([f"{r['product_name']}: {r.get('top_positive_keywords','—') if pd.notna(r.get('top_positive_keywords')) and str(r.get('top_positive_keywords','')).strip() else '—'}" for _, r in ls.iterrows()])
        neg_kw = "; ".join([f"{r['product_name']}: {r.get('top_negative_keywords','—') if pd.notna(r.get('top_negative_keywords')) and str(r.get('top_negative_keywords','')).strip() else '—'}" for _, r in ls.iterrows()])

    market_struct = "寡头市场" if cr2_val > 60 else "分散市场"

    prompt = f"""You are a GCC Middle East consumer electronics competitive strategy analyst. Generate an executable competitive strategy based on the following data.

## Category Context
- Category: {detected_category}
- Target Market: UAE/KSA (Middle East)
- Products: {product_names}
- Tiers: Core {core_n} / Benchmark {bm_n} / Potential {pt_n}

## Market Data
- Avg Price: AED {avg_p} (Range: AED {min_p} ~ AED {max_p})
- Avg Rating: {avg_r}/5 (Max: {max_r}, Min: {min_r})
- Total Reviews: {total_rev_s}
- CR2 Concentration: {cr2_val:.0f}% ({market_struct})
- Avg Listing Quality: {avg_lq}/10
- Avg Positive Sentiment: {avg_sent}%
- BSR Range: {bsr_min} ~ {bsr_max}

## Competitor Detail
{product_table}

## Sentiment Keywords
- Positive: {pos_kw}
- Negative: {neg_kw}

## SWOT
- Strengths: {s_text}
- Weaknesses: {w_text}
- Opportunities: {o_text}
- Threats: {t_text}

## Output Requirements
Return ONLY a valid JSON object (no markdown fences, no extra text) with this exact structure:
{{
  "short_term": [{{"strategy": "...", "action": "...", "expected_impact": "...", "metric": "...", "timeline": "..."}}],
  "mid_term": [{{"strategy": "...", "action": "...", "expected_impact": "...", "metric": "...", "timeline": "..."}}],
  "long_term": [{{"strategy": "...", "action": "...", "expected_impact": "...", "metric": "...", "timeline": "..."}}],
  "risks": [{{"risk": "...", "probability": "High/Medium/Low", "mitigation": "..."}}]
}}

## Principles
1. Every strategy must be data-driven, reference specific values from the data above
2. Actions must be concrete and executable, not generic
3. Include Middle East localization (Arabic keywords, Ramadan, White Friday, local payment)
4. Quantify expected impact with percentages or numbers
5. Priority order: close the biggest gaps first

## User's Specific Requirements
{user_prompt}

If the user's requirements above are not empty, prioritize them and tailor the strategy accordingly.
"""

    try:
        api_key = _get_secret("GROQ_API_KEY")
        if not api_key:
            raise ValueError("GROQ_API_KEY not configured")
        client = groq.Groq(api_key=api_key)
        resp = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=3000,
        )
        text = resp.choices[0].message.content.strip()
        # Strip markdown fences if present
        if text.startswith("```"):
            text = text.split("\n", 1)[1]
            text = text.rsplit("```", 1)[0]
        return json.loads(text)
    except Exception as e:
        # Fallback: data-driven template
        return _fallback_strategy(info_f, latest_f, comp_f, cr2_val, price_span, avg_lq, avg_sent, total_rev_s, detected_category, cheapest, best_rated, most_reviews, bsr_min, bsr_max)

def _fallback_strategy(info_f, latest_f, comp_f, cr2_val, price_span, avg_lq, avg_sent, total_rev_s, detected_category, cheapest, best_rated, most_reviews, bsr_min, bsr_max):
    """Rule-based fallback strategy when Groq API is unavailable."""
    return {
        "short_term": [
            {"strategy": "Listing质量优化", "action": f"1. 在所有SKU中添加阿拉伯语关键词\n2. 对标{best_rated}的Listing结构提升A+内容\n3. 用Amazon Vine获取首批评论\n4. 修复差评中反复提到的问题点", "expected_impact": "转化率提升10-15%", "metric": f"Listing质量分数从{avg_lq}/10提升至{min(10, avg_lq+2)}/10", "timeline": "2周"},
            {"strategy": "竞争性定价调整", "action": f"1. 核心SKU对标{cheapest}的定价\n2. 设置动态定价规则（周末/促销季降价5-10%）\n3. 高评分产品维持溢价但增加Coupon", "expected_impact": "价格竞争力指数提升20%", "metric": "价格排名进入Top 3", "timeline": "1个月"},
            {"strategy": "评论管理机制", "action": f"1. 设置24小时内回复差评的SLA\n2. 对{most_reviews}({total_rev_s}条评论)的正面评论模式做竞品分析\n3. 用Insert Card引导留评", "expected_impact": "评论增长率提升30%", "metric": "回复率>95%, 评分稳定在4.0+", "timeline": "2周"}
        ],
        "mid_term": [
            {"strategy": f"{detected_category}功能对标升级", "action": f"1. 拆解{best_rated}的Top功能进行对标\n2. 开发斋月限定礼盒装\n3. 增加本地化功能（阿拉伯语界面/本地支付）", "expected_impact": "差异化优势建立，预期增长10-15%份额", "metric": "功能对标完成率>80%", "timeline": "3个月"},
            {"strategy": "评论量计划", "action": f"1. Amazon Vine计划投放核心SKU\n2. 与中东KOL合作开箱视频\n3. 售后邮件跟进自动邀请留评", "expected_impact": f"月均新增评论提升至目标水平", "metric": f"+{int(info_f['review_count'].max() * 0.1):,}条/季度", "timeline": "3个月"},
            {"strategy": "季节性营销日历", "action": "1. Ramadan套餐（买赠+限时折扣）\n2. White Friday提前30天预热\n3. 返校季学生优惠方案", "expected_impact": "促销期间销量提升30-50%", "metric": "促销ROI > 3x", "timeline": "按季节节点"}
        ],
        "long_term": [
            {"strategy": "品牌差异化建设", "action": f"1. 注册GCC本地商标\n2. 开发品类专属创新（如超长保修/本地化包装）\n3. 建设品牌旗舰店页面\n4. 阿拉伯语品牌故事视频", "expected_impact": "品牌搜索量提升50%", "metric": "品牌直接流量占比>25%", "timeline": "6-12个月"},
            {"strategy": "多渠道拓展", "action": "1. Noon.com上架核心SKU\n2. 自建DTC独立站（Shopify + Tabby分期付款）\n3. 考虑进入Carrefour线下渠道", "expected_impact": "收入来源多元化，非Amazon渠道占30%", "metric": "非Amazon渠道占比>30%", "timeline": "6个月"},
            {"strategy": "数据驱动运营体系", "action": "1. 搭建竞品价格监控看板\n2. 建立BSR排名追踪系统\n3. 评论情感自动预警机制", "expected_impact": "决策效率提升50%", "metric": "数据驱动决策覆盖率>80%", "timeline": "6-12个月"}
        ],
        "risks": [
            {"risk": f"价格战（特别是白五期间）", "probability": "高", "mitigation": "提前制定分层定价策略，保留利润空间"},
            {"risk": "新品牌/白牌低价冲击", "probability": "中", "mitigation": "强调品牌价值+保修服务差异化"},
            {"risk": f"{detected_category}品类市场增速放缓", "probability": "低", "mitigation": "拓展相邻品类分散风险"}
        ]
    }


# ══════════════════════════════
#  CUSTOM CSS (premium light theme)
# ══════════════════════════════
st.markdown("""
<style>
.stApp { background-color: #FAF8F5; }
div[data-testid="stSidebar"] { background-color: #FFFFFF; border-right: 1px solid #E5E7EB; }
h1, h2, h3, h4 { color: #1E293B !important; font-weight: 600 !important; letter-spacing: -0.02em; }
.stSubheader { color: #1E293B !important; }
.stMetric label { color: #6B7280 !important; font-weight: 500; font-size: 0.8rem; text-transform: uppercase; letter-spacing: 0.03em; }
.stMetric [data-testid="stMetricValue"] { color: #1E293B !important; font-size: 1.8rem !important; font-weight: 700; }
.stMetric [data-testid="stMetricDelta"] { color: #2D5A5E !important; }
div[data-testid="stTabs"] button { color: #6B7280 !important; font-weight: 500; }
div[data-testid="stTabs"] button[aria-selected="true"] { color: #1E293B !important; border-bottom-color: #2D5A5E !important; font-weight: 600; }
.stButton button { background-color: #2D5A5E !important; color: #FFFFFF !important; font-weight: 500; border: none; border-radius: 6px; font-size: 0.85rem; }
.stButton button:hover { background-color: #1A3C3F !important; }
div[data-testid="stCaptionContainer"] { color: #6B7280 !important; }
.streamlit-expanderHeader { color: #1E293B !important; background: #FFFFFF !important; border: 1px solid #E5E7EB; border-radius: 6px; }
div[data-testid="stDataFrame"] { background: #FFFFFF !important; border-radius: 8px; border: 1px solid #E5E7EB; }
div[data-testid="stMetric"] { background: #FFFFFF; padding: 14px; border-radius: 10px; box-shadow: 0 1px 2px rgba(0,0,0,0.04); border: 1px solid #E5E7EB; }
div.stAlert { background-color: #FFFFFF !important; border: 1px solid #E5E7EB; }
.stTabs [data-baseweb="tab-list"] { background-color: #FFFFFF; padding: 6px; border-radius: 10px; border: 1px solid #E5E7EB; }
section[data-testid="stSidebar"] .stMarkdown { color: #1E293B; }
.stCheckbox label { color: #374151 !important; font-weight: 400; font-size: 0.85rem; }
.stSelectbox label { color: #6B7280 !important; font-weight: 500; font-size: 0.75rem; text-transform: uppercase; letter-spacing: 0.04em; }
div[data-baseweb="select"] > div { background: #FFFFFF !important; border: 1px solid #E5E7EB !important; border-radius: 6px !important; }
div[data-baseweb="input"] > div { border: 1px solid #E5E7EB !important; border-radius: 6px !important; }
.stTextInput input { color: #1E293B !important; }
div.stInfo { background-color: #F0F5F4 !important; border: 1px solid #D1DCDA !important; color: #2D5A5E !important; }
</style>
""", unsafe_allow_html=True)

# RTL support for Arabic
if lang == "ar":
    st.markdown("""
<style>
.stApp { direction: rtl; }
.stMarkdown, .stText, .stCaption, .stSubheader, .streamlit-expanderHeader { text-align: right; }
div[data-testid="stSidebar"] { direction: rtl; }
div[data-testid="column"] { direction: rtl; }
.stTabs [data-baseweb="tab-list"] { direction: rtl; }
div[data-testid="stMetric"] { direction: rtl; text-align: center; }
.stDataFrame { direction: rtl; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════
#  HEADER
# ══════════════════════════════
hcol1, hcol2 = st.columns([4, 1])
with hcol1:
    st.title(L["title"][lang])
    st.caption(L["subtitle"][lang])
with hcol2:
    cc1, cc2, cc3 = st.columns(3)
    with cc1:
        if st.button("🇬🇧 EN", use_container_width=True):
            st.session_state.lang = "en"; st.session_state.ai_strategy = None; st.rerun()
    with cc2:
        if st.button("🇸🇦 AR", use_container_width=True):
            st.session_state.lang = "ar"; st.session_state.ai_strategy = None; st.rerun()
    with cc3:
        if st.button("🇨🇳 CN", use_container_width=True):
            st.session_state.lang = "zh"; st.session_state.ai_strategy = None; st.rerun()

# ══════════════════════════════
#  LEFT PANEL
# ══════════════════════════════
with st.sidebar:
    st.markdown(f"### {L['input'][lang]}")

    # ── 1. Cross-category search ──
    search_q = st.text_input("", placeholder="搜索产品 / Search products...",
                              label_visibility="collapsed", key="global_search_input")

    if search_q:
        matches = []
        for c_name, c_data in cats.items():
            for _, row in c_data["info"].iterrows():
                pn = row["product_name"]
                if search_q.lower() in pn.lower():
                    matches.append((c_name, pn))
        if matches:
            st.markdown("<div style='font-size:0.75rem; color:#888; margin:-8px 0 4px;'>搜索结果 / Results:</div>",
                        unsafe_allow_html=True)
            for c_name, pn in matches[:6]:
                btn_label = f"{pn}  —  {cat_labels.get(c_name, c_name)}"
                if st.button(btn_label, key=f"gs_{c_name}_{pn}", use_container_width=True):
                    if c_name != st.session_state.get("_detected_category"):
                        st.session_state._preselect_product = pn
                        st.session_state._detected_category = c_name
                        st.session_state.ai_strategy = None
                        st.rerun()

    # ── 2. Brand filter (within current category) ──
    brand_cats = {b: set() for b in ALL_BRANDS}
    for c_name, c_data in cats.items():
        for _, row in c_data["info"].iterrows():
            pname = row["product_name"]
            for b in ALL_BRANDS:
                if pname.lower().startswith(b.lower()):
                    brand_cats[b].add(c_name)
                    break
    active_brands = sorted(b for b, cs in brand_cats.items() if cs)
    brand_opts = ["All Brands / 全部品牌"] + active_brands
    sel_brand = st.selectbox("品牌 / Brand", brand_opts, key="brand_filter")

    # ── 3. Category selector ──
    cat_labels = {
        "phone": "Phone / 手机", "earphone": "Earphone / 耳机",
        "charger": "Charger / 充电器", "powerbank": "Power Bank / 充电宝",
        "speaker": "Speaker / 音箱", "vacuum": "Vacuum / 吸尘器",
        "camera": "Camera / 摄像头", "projector": "Projector / 投影仪",
        "powerstation": "Power Station / 移动电站",
    }
    available_cats = [c for c in cat_labels if c in cats]
    cat_options = [cat_labels[c] for c in available_cats]
    label_to_key = {cat_labels[c]: c for c in available_cats}

    default_cat_idx = 0
    saved_cat = st.session_state.get("_detected_category")
    if saved_cat and saved_cat in available_cats:
        default_cat_idx = available_cats.index(saved_cat)

    selected_cat_label = st.selectbox("品类 / Category", cat_options, index=default_cat_idx,
                                       label_visibility="collapsed", key="cat_selector")
    detected_category = label_to_key[selected_cat_label]

    if detected_category != st.session_state.get("_detected_category"):
        st.session_state.ai_strategy = None
    st.session_state._detected_category = detected_category
    st.session_state.search_activated = True

    analyze_clicked = False

    # ── 4. Single product selection + selectable auto-matched competitors ──
    if detected_category in cats:
        cat_data = cats[detected_category]
        info = cat_data["info"]
        tiers = {"core": [], "benchmark": [], "potential": []}
        for _, row in info.iterrows():
            t = row.get("tier", "core")
            if t in tiers:
                tiers[t].append(row["product_name"])

        all_cat_full = []
        for t_name in ["core", "benchmark", "potential"]:
            all_cat_full.extend(tiers[t_name])

        # Filtered list for target product selector only
        all_cat_filtered = all_cat_full[:]
        if sel_brand and sel_brand != "All Brands / 全部品牌":
            all_cat_filtered = [p for p in all_cat_filtered
                                if p.lower().startswith(sel_brand.lower())]

        if not all_cat_filtered:
            st.info(("No matching products." if lang == "en" else "没有匹配的产品。"))
            selected_competitors = []
        else:
            st.divider()
            st.markdown("#### 选择分析产品 / Select Target")

            # Handle search jump preselect
            preselect = st.session_state.pop("_preselect_product", None)
            default_idx = 0
            if preselect and preselect in all_cat_filtered:
                default_idx = all_cat_filtered.index(preselect)

            sel_product = st.selectbox("", all_cat_filtered, index=default_idx,
                                        label_visibility="collapsed",
                                        key=f"target_prod_{detected_category}")

            # ── Auto-match competitors (using FULL category, not filtered by brand) ──
            def _auto_match(product, info_df, all_products, max_n=5):
                """Match competitors by tier, brand diversity, and price proximity."""
                prod_row = info_df[info_df["product_name"] == product]
                if prod_row.empty:
                    return []
                prod_tier = prod_row.iloc[0].get("tier", "core")
                prod_brand = _extract_brand(product)
                prod_price = float(prod_row.iloc[0].get("base_price_aed", 0))

                candidates = [p for p in all_products if p != product]
                scored = []
                for p in candidates:
                    pr = info_df[info_df["product_name"] == p]
                    if pr.empty:
                        continue
                    r = pr.iloc[0]
                    score = 0
                    if r.get("tier") == prod_tier:
                        score += 3
                    if _extract_brand(p) != prod_brand:
                        score += 1.5
                    p_price = float(r.get("base_price_aed", 0))
                    if p_price > 0 and prod_price > 0:
                        ratio = min(p_price, prod_price) / max(p_price, prod_price)
                        score += ratio * 2
                    p_rating = float(r.get("rating", 0))
                    if p_rating > 0:
                        score += p_rating / 5
                    scored.append((p, score))

                scored.sort(key=lambda x: -x[1])
                return [s[0] for s in scored[:max_n]]

            matched = _auto_match(sel_product, info, all_cat_full)
            if matched:
                st.markdown(f"<div style='font-size:0.8rem; color:#666; margin:8px 0 4px;'>"
                            f"勾选需要对比的竞品 / Select competitors to compare</div>",
                            unsafe_allow_html=True)
                checked_comps = []

                # Group matched competitors by tier
                grouped = {"core": [], "benchmark": [], "potential": []}
                for m in matched:
                    for t_name, plist in tiers.items():
                        if m in plist:
                            grouped[t_name].append(m)
                            break

                tier_style = {
                    "core": ("Core", "#6B7280"),
                    "benchmark": ("Benchmark", "#6B7280"),
                    "potential": ("Potential", "#6B7280"),
                }
                for t_name in ["core", "benchmark", "potential"]:
                    prods = grouped[t_name]
                    if not prods:
                        continue
                    label, _ = tier_style.get(t_name, ("", "#888"))
                    st.markdown(
                        f"<div style='font-size:0.7rem;font-weight:500;color:#6B7280;"
                        f"text-transform:uppercase;letter-spacing:0.06em;"
                        f"margin:10px 0 2px;border-bottom:1px solid #E5E7EB;"
                        f"padding-bottom:2px;'>{label}</div>",
                        unsafe_allow_html=True)
                    for m in prods:
                        ck_key = f"ck_{detected_category}_{m}"
                        if st.checkbox(m, value=True, key=ck_key):
                            checked_comps.append(m)

                selected_competitors = [sel_product] + checked_comps
            else:
                selected_competitors = [sel_product]

            if len(selected_competitors) < 2:
                st.caption("勾选至少 1 个竞品才能分析 / Check at least 1 competitor")
    else:
        selected_competitors = []

    # ── Market + Analyze button ──
    st.divider()
    markets = ["UAE", "KSA", "Qatar", "Kuwait", "Oman", "Bahrain", "GCC All"]
    st.selectbox(L["market"][lang], markets, index=6, key="market_sel")
    if len(selected_competitors) >= 2:
        analyze_clicked = st.button(L["analyze"][lang], type="primary", use_container_width=True)
    else:
        st.info(("Select a product to auto-match competitors." if lang == "en" else "请选择一个产品以自动匹配竞品。"))

    st.divider()
    st.caption("v2.1 Demo · 7-Segment Framework")

    # ── API Key & Refresh ──
    st.divider()
    st.markdown("""
    <div style="font-size:0.75rem; font-weight:600; color:#6B7280; text-transform:uppercase; letter-spacing:1px; margin-bottom:8px;">数据采集</div>
    """, unsafe_allow_html=True)

    # Resolve API key: st.secrets → env var → session state
    saved_key = st.session_state.get("scrapingdog_key", "")
    api_key = saved_key or _get_secret("SCRAPINGDOG_API_KEY")

    if not api_key:
        user_key = st.text_input("", placeholder="输入 Scrapingdog API Key",
                                  type="password", label_visibility="collapsed",
                                  key="api_key_input")
        if user_key:
            st.session_state.scrapingdog_key = user_key
            st.rerun()
    else:
        if st.button("Refresh from Amazon.ae", use_container_width=True, type="secondary"):
            with st.spinner("Fetching real data from Amazon.ae..."):
                try:
                    from collector import run_collection
                    stats = run_collection(api_key=api_key)
                    if "error" in stats:
                        st.markdown(
                            f"<div style='font-size:0.8rem; color:#B91C1C; background:#FEF2F2; "
                            f"padding:8px 12px; border-radius:6px; text-align:center;'>"
                            f"{stats['error']}</div>",
                            unsafe_allow_html=True)
                    else:
                        st.cache_data.clear()
                        st.markdown(
                            f"<div style='font-size:0.8rem; color:#2D5A5E; background:#F0F5F4; "
                            f"padding:8px 12px; border-radius:6px; text-align:center;'>"
                            f"Updated {stats['products_updated']} products, "
                            f"{stats['products_failed']} failed. Refreshing...</div>",
                            unsafe_allow_html=True)
                        st.rerun()
                except Exception:
                    st.markdown(
                        "<div style='font-size:0.8rem; color:#B91C1C; background:#FEF2F2; "
                        "padding:8px 12px; border-radius:6px; text-align:center;'>"
                        "Data collection failed. Please try again later.</div>",
                        unsafe_allow_html=True)

# ══════════════════════════════
#  RIGHT PANEL
# ══════════════════════════════
if not st.session_state.search_activated or not detected_category or detected_category not in cats:
    st.info(L["waiting"][lang])
    st.stop()

cat_data = cats[detected_category]
comp_df = cat_data["comp"]
info_df = cat_data["info"]
reviews_df = cat_data["reviews"]
sentiment_df = cat_data.get("sentiment", pd.DataFrame())
info_f = info_df[info_df["product_name"].isin(selected_competitors)]
comp_f = comp_df[comp_df["product_name"].isin(selected_competitors)]
sentiment_f = sentiment_df[sentiment_df["product_name"].isin(selected_competitors)] if not sentiment_df.empty else pd.DataFrame()

# ── Tab 4 prep: brand-level aggregation ──
latest_all = comp_df.sort_values("date").groupby("product_name").last().reset_index()
latest_f = latest_all[latest_all["product_name"].isin(selected_competitors)]
brand_product_map = _get_brands_for_products(selected_competitors)
selected_brands = list(brand_product_map.keys())

tab1, tab2, tab3, tab4 = st.tabs([L["tab1"][lang], L["tab2"][lang], L["tab3"][lang], L["tab4"][lang]])

# ═════════════════════════════════════
#  TAB 1: FULL 6-SEGMENT ANALYSIS
# ═════════════════════════════════════
with tab1:
    if len(selected_competitors) < 2:
        st.info(("Select at least 2 competitors." if lang == "en" else "请至少选择 2 个竞品。" if lang == "zh" else "اختر منافسين على الأقل"))
        st.stop()

    # ─────────────────────────────────
    #  SECTION 0: 竞品对标看板 (BENCHMARKING DASHBOARD)
    # ─────────────────────────────────
    st.markdown(("## Competitive Benchmarking Dashboard" if lang == "en" else "## 竞品对标看板" if lang == "zh" else "## لوحة المقارنة التنافسية"))

    # Product header cards (tier + name + price + rating + key tags)
    with st.container(border=True):
        pcols = st.columns(len(selected_competitors))
        tier_emojis = {"core": "🔴", "benchmark": "🟢", "potential": "🟡"}
        for i, (_, row) in enumerate(info_f.iterrows()):
            with pcols[i]:
                te = tier_emojis.get(row.get("tier", ""), "⚪")
                tl = row.get("tier", "").capitalize()
                price_val = latest_f[latest_f["product_name"] == row["product_name"]]["price"].values[0]
                seller_type = row.get("seller_type", "—")
                listing_score = row.get("listing_quality_score", "—")
                warranty = row.get("warranty_months", "—")
                ad_spend = row.get("ad_spend_estimate", "—")
                st.markdown(f"""
                <div style="text-align:center; padding:12px; border-radius:10px; border:1px solid #E5E7EB; background:#FFFFFF;">
                    <div style="font-size:0.8rem; color:#6B7280; margin-bottom:4px;">{te} {tl}</div>
                    <div style="font-size:1.1rem; font-weight:700; color:#1E293B;">{row['product_name']}</div>
                    <div style="font-size:1.4rem; font-weight:700; color:#2D5A5E; margin:4px 0;">AED {int(price_val)}</div>
                    <div style="font-size:0.85rem; color:#6B7280;">{row['rating']}/5 · {int(row['review_count']):,} reviews</div>
                    <div style="font-size:0.75rem; color:#8899AA; margin-top:6px; display:flex; flex-wrap:wrap; justify-content:center; gap:4px;">
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">{seller_type}</span>
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">LQ {listing_score}/10</span>
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">{warranty}m warranty</span>
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">{ad_spend}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    # Full specs comparison table
    with st.container(border=True):
        st.markdown(("**Specification Comparison**" if lang == "en" else "**规格对比**" if lang == "zh" else "**مقارنة المواصفات**"))

        # Define dimension rows dynamically based on category
        # Helper: get latest price for a product
        def _lp(name):
            return latest_f[latest_f["product_name"] == name]["price"].values[0]
        def _lv(name, col):
            return latest_f[latest_f["product_name"] == name][col].values[0]

        common_dims = [
            ("Current Price", "price", "numeric", "AED {:,.0f}",
             lambda r, p: f"AED {int(p)}"),
            ("Discount %", "discount", "numeric", "{:.1f}%",
             lambda r, p: f"{_lv(r['product_name'], 'discount'):.1f}%"),
            ("Rating", "rating", "numeric", "{:.1f}",
             lambda r, p: f"{r['rating']}/5"),
            ("Reviews", "review_count", "numeric", "{:,.0f}",
             lambda r, p: f"{int(r['review_count']):,}"),
            ("Est. Daily Sales", "estimated_sales", "numeric", "{:,.0f}",
             lambda r, p: f"{int(_lv(r['product_name'], 'estimated_sales')):,}"),
            ("Review Growth/Day", "review_growth", "numeric", "{:,.0f}",
             lambda r, p: f"{int(_lv(r['product_name'], 'review_growth')):,}"),
            ("Tier", "tier", "text", "{}",
             lambda r, p: (tier_emojis.get(r['tier'], '') + ' ' + r['tier'].capitalize())),
            ("Seller", "seller" if "seller" in info_f.columns else "seller_type", "text", "{}",
             lambda r, p: str(r.get("seller", r.get("seller_type", "—")))),
        ]

        # Market share (calculated)
        total_reviews = info_f["review_count"].sum()
        market_share_dims = []
        if total_reviews > 0:
            market_share_dims = [
                ("Market Share", "review_count", "numeric", "{:.1f}%",
                 lambda r, p: f"{r['review_count'] / total_reviews * 100:.1f}%"),
            ]

        # Price vs. base price comparison (earphone only: base_price_aed exists)
        price_vs_base = []
        if "base_price_aed" in info_f.columns:
            def _price_vs_base_fn(r, p):
                bp = r.get("base_price_aed")
                if bp and bp > 0:
                    diff = p - bp
                    sign = "+" if diff > 0 else ""
                    return f"AED {int(p)} (vs base {int(bp)}, {sign}{int(diff)})"
                return f"AED {int(p)}"
            price_vs_base = [("Price vs Base", "price", "text", "{}", _price_vs_base_fn)]

        # Conversion rate from latest_f
        conv_dim = [
            ("Conversion Rate", "conversion_rate", "numeric", "{:.2f}%",
             lambda r, p: f"{_lv(r['product_name'], 'conversion_rate')*100:.2f}%"),
        ]

        # New columns from enhanced data
        new_dims = []
        if "listing_quality_score" in info_f.columns:
            new_dims.append(("Listing Quality", "listing_quality_score", "numeric", "{:.0f}/10", None))
        if "social_mentions" in info_f.columns:
            new_dims.append(("Social Mentions", "social_mentions", "numeric", "{:,.0f}", None))
        if "warranty_months" in info_f.columns:
            new_dims.append(("Warranty", "warranty_months", "numeric", "{} months", None))
        if "seller_type" in info_f.columns:
            new_dims.append(("Seller Type", "seller_type", "text", "{}", None))

        # Category-specific numeric + text dims
        cat_spec_dims = []
        if detected_category == "earphone":
            cat_spec_dims = [
                ("Battery Life", "battery_hours", "numeric", "{}h", None),
                ("ANC Type", "anc_type", "text", "{}", None),
                ("Water Resistance", "water_resistance", "text", "{}", None),
                ("Weight", "weight_g", "numeric", "{}g", None),
                ("Connection", "connection", "text", "{}", None),
                ("Target User", "target_user", "text", "{}", None),
                ("Release", "release_date", "text", "{}", None),
                ("Seller", "seller", "text", "{}", None),
            ]
        elif detected_category == "phone":
            cat_spec_dims = [
                ("Processor", "processor", "text", "{}", None),
                ("RAM", "ram", "text", "{}", None),
                ("Storage", "storage", "text", "{}", None),
                ("Camera", "camera", "text", "{}", None),
                ("Screen", "screen", "text", "{}", None),
                ("Battery", "battery", "text", "{}", None),
                ("OS", "os", "text", "{}", None),
                ("Weight", "weight", "text", "{}", None),
                ("Waterproof", "waterproof", "text", "{}", None),
                ("Release", "release", "text", "{}", None),
            ]
        elif detected_category == "charger":
            cat_spec_dims = [
                ("Wattage", "wattage", "text", "{}", None),
                ("Ports", "ports", "text", "{}", None),
                ("GaN Tech", "gan_tech", "text", "{}", None),
                ("Cable Included", "cable_included", "text", "{}", None),
                ("Safety", "safety_features", "text", "{}", None),
                ("Weight", "charger_weight_g", "numeric", "{}g", None),
            ]
        elif detected_category == "powerbank":
            cat_spec_dims = [
                ("Capacity", "capacity_mah", "text", "{}", None),
                ("Output Power", "power_output_w", "numeric", "{}W", None),
                ("Ports", "pb_ports", "text", "{}", None),
                ("Fast Charge", "fast_charge_protocol", "text", "{}", None),
                ("Battery Type", "battery_type", "text", "{}", None),
                ("Weight", "pb_weight_g", "numeric", "{}g", None),
                ("Passthrough", "passthrough", "text", "{}", None),
            ]
        elif detected_category == "speaker":
            cat_spec_dims = [
                ("Power Output", "speaker_power_output_w", "numeric", "{}W", None),
                ("Frequency Range", "frequency_range", "text", "{}", None),
                ("Battery Life", "speaker_battery_hours", "numeric", "{}h", None),
                ("Waterproof", "speaker_waterproof", "text", "{}", None),
                ("Connectivity", "speaker_connectivity", "text", "{}", None),
                ("Drivers", "drivers_config", "text", "{}", None),
                ("Weight", "speaker_weight_g", "numeric", "{}g", None),
            ]
        elif detected_category == "vacuum":
            cat_spec_dims = [
                ("Suction", "suction_pa", "text", "{}", None),
                ("Battery Runtime", "battery_minutes", "numeric", "{}min", None),
                ("Dust Bin", "dust_bin_ml", "numeric", "{}ml", None),
                ("Mapping", "mapping_type", "text", "{}", None),
                ("Auto Empty", "auto_empty", "text", "{}", None),
                ("Mopping", "mopping", "text", "{}", None),
                ("Height", "height_mm", "numeric", "{}mm", None),
            ]
        elif detected_category == "camera":
            cat_spec_dims = [
                ("Resolution", "camera_resolution", "text", "{}", None),
                ("Field of View", "field_of_view", "text", "{}", None),
                ("Battery", "camera_battery_type", "text", "{}", None),
                ("Storage", "camera_storage", "text", "{}", None),
                ("Night Vision", "night_vision", "text", "{}", None),
                ("AI Detection", "ai_detection", "text", "{}", None),
                ("Waterproof", "camera_waterproof_rating", "text", "{}", None),
            ]
        elif detected_category == "projector":
            cat_spec_dims = [
                ("Brightness", "lumens", "numeric", "{} lumens", None),
                ("Resolution", "proj_resolution", "text", "{}", None),
                ("Contrast", "contrast_ratio", "text", "{}", None),
                ("Battery Life", "proj_battery_hours", "numeric", "{}h", None),
                ("Projection Size", "projection_size", "text", "{}", None),
                ("Connectivity", "proj_connectivity", "text", "{}", None),
                ("Speakers", "speakers_w", "numeric", "{}W", None),
                ("Weight", "weight_kg", "numeric", "{}kg", None),
            ]
        elif detected_category == "powerstation":
            cat_spec_dims = [
                ("Capacity", "capacity_wh", "text", "{}", None),
                ("AC Output", "ac_output_w", "numeric", "{}W", None),
                ("AC Ports", "ac_ports", "text", "{}", None),
                ("USB-C Ports", "ps_usbc_ports", "numeric", "{} ports", None),
                ("USB-C Output", "usbc_output_w", "numeric", "{}W", None),
                ("Solar Input", "solar_input_w", "numeric", "{}W", None),
                ("Weight", "ps_weight_kg", "numeric", "{}kg", None),
                ("Charge Time", "charging_time_h", "text", "{}", None),
            ]

        all_dims = common_dims + market_share_dims + price_vs_base + conv_dim + new_dims + cat_spec_dims

        # Build HTML table
        html_rows = []
        header_cells = "<th style='padding:10px; text-align:left; background:#1A2332; color:#FFFFFF; border:1px solid #2A3A4A; font-weight:600;'>Dimension</th>"
        for _, row in info_f.iterrows():
            te = tier_emojis.get(row.get("tier", ""), "⚪")
            header_cells += f"<th style='padding:10px; text-align:center; background:#1A2332; color:#FFFFFF; border:1px solid #2A3A4A; font-weight:600;'>{te} {row['product_name']}</th>"
        html_rows.append(f"<tr>{header_cells}</tr>")

        for dim in all_dims:
            label, col, dtype, fmt, custom_fn = dim
            cells = f"<td style='padding:10px; font-weight:600; color:#1A2332; border:1px solid #E8ECF0; background:#F5F7FA; white-space:nowrap;'>{label}</td>"
            best_val = None
            best_idx = -1
            vals = []

            for idx, (_, row) in enumerate(info_f.iterrows()):
                if custom_fn:
                    pv = latest_f[latest_f["product_name"] == row["product_name"]]["price"].values[0]
                    val = custom_fn(row, pv)
                elif dtype == "numeric":
                    raw = row.get(col)
                    if raw is not None and raw != "":
                        try:
                            val_num = float(raw)
                            val = fmt.format(val_num)
                            vals.append(val_num)
                            if best_val is None or (
                                col in ("rating", "review_count", "battery_hours") and val_num > best_val
                            ) or (
                                col in ("price", "weight_g") and val_num < best_val
                            ) or (
                                col not in ("rating", "review_count", "battery_hours", "price", "weight_g") and
                                (best_val is None or val_num > best_val)
                            ):
                                best_val = val_num
                                best_idx = idx
                        except (ValueError, TypeError):
                            val = str(raw) if raw else "—"
                    else:
                        val = "—"
                else:
                    val = str(row.get(col, "—")) if row.get(col) else "—"
                vals.append(val)

            for idx, val_str in enumerate(vals):
                is_best = (dtype == "numeric" and best_val is not None and best_idx == idx)
                bg = "#E8F8F5" if is_best else "#FFFFFF"
                fw = "700" if is_best else "400"
                cells += f"<td style='padding:10px; text-align:center; color:#1A2332; border:1px solid #E8ECF0; background:{bg}; font-weight:{fw};'>{val_str}</td>"
            html_rows.append(f"<tr>{cells}</tr>")

        html_table = f"""
        <div style="overflow-x:auto; border-radius:8px; border:1px solid #E8ECF0;">
            <table style="width:100%; border-collapse:collapse; font-size:0.85rem;">
                {''.join(html_rows)}
            </table>
        </div>
        """
        st.markdown(html_table, unsafe_allow_html=True)

        # Benchmarking summary text
        st.markdown("---")
        total_dims = len(common_dims) + len(cat_spec_dims)
        top_product = info_f.loc[info_f["rating"].idxmax(), "product_name"]
        top_dims_count = {}
        for _, row in info_f.iterrows():
            top_dims_count[row["product_name"]] = 0

        # Count how many numeric dimensions each product leads
        for dim in all_dims:
            _, col, dtype, _, _ = dim
            if dtype == "numeric":
                vals = {}
                for _, row in info_f.iterrows():
                    try:
                        v = float(row.get(col, 0))
                        vals[row["product_name"]] = v
                    except (ValueError, TypeError):
                        pass
                if vals:
                    if col in ("price", "weight_g", "weight"):
                        winner = min(vals, key=vals.get)
                    else:
                        winner = max(vals, key=vals.get)
                    top_dims_count[winner] = top_dims_count.get(winner, 0) + 1

        leader = max(top_dims_count, key=top_dims_count.get)
        leader_count = top_dims_count[leader]
        price_range = f"AED {int(latest_f['price'].min())} - AED {int(latest_f['price'].max())}"
        avg_rating = round(info_f["rating"].mean(), 1)
        total_rev = int(info_f["review_count"].sum())

        insight_text_en = f"""**Benchmarking Summary**
- **Market Landscape**: {len(selected_competitors)} products analyzed across {detected_category} category, price range {price_range}, avg rating {avg_rating}/5, {total_rev:,} total reviews.
- **Leader**: *{leader}* leads in {leader_count} out of {len(all_dims)} measurable dimensions, making it the strongest competitor in this set.
- **Top Performer**: *{top_product}* has the highest rating ({info_f['rating'].max()}/5), indicating strongest user satisfaction.
- **Best Value**: *{info_f.loc[latest_f['price'].idxmin(), 'product_name']}* offers the lowest price at AED {int(latest_f['price'].min())}, {int(latest_f['price'].max() - latest_f['price'].min())} AED below the most expensive option.
- **Strategic Insight**: Focus competitive response on dimensions where *{leader}* currently dominates — closing these gaps offers the highest ROI. Consider leveraging price advantage against premium competitors."""
        insight_text_ar = f"""**ملخص المقارنة**
- **مشهد السوق**: تحليل {len(selected_competitors)} منتجات في فئة {detected_category}، نطاق سعري {price_range}، متوسط تقييم {avg_rating}/5، إجمالي {total_rev:,} مراجعة.
- **الرائد**: *{leader}* يتصدر في {leader_count} من أصل {len(all_dims)} بعداً قابلاً للقياس.
- **الأفضل تقييماً**: *{top_product}* الأعلى تقييماً ({info_f['rating'].max()}/5).
- **أفضل قيمة**: *{info_f.loc[latest_f['price'].idxmin(), 'product_name']}* بأقل سعر {int(latest_f['price'].min())} درهم."""

        insight_text_zh = f"""**对标总结**
- **市场格局**: 分析 {len(selected_competitors)} 个 {detected_category} 产品, 价格区间 {price_range}, 平均评分 {avg_rating}/5, 共 {total_rev:,} 条评论.
- **领先者**: *{leader}* 在 {len(all_dims)} 个可测量维度中领先 {leader_count} 项.
- **最佳表现**: *{top_product}* 评分最高 ({info_f['rating'].max()}/5).
- **最优价值**: *{info_f.loc[latest_f['price'].idxmin(), 'product_name']}* 价格最低 AED {int(latest_f['price'].min())}."""

        st.info(insight_text_en if lang == "en" else insight_text_zh if lang == "zh" else insight_text_ar)

    st.divider()

    # ─────────────────────────────────
    #  SECTION 1: SUMMARY + KEY INSIGHTS
    # ─────────────────────────────────
    st.subheader(L["sec1"][lang])
    with st.container(border=True):
        # KPI row with more metrics
        kcols = st.columns(5)
        # Calculate sentiment score
        avg_pos = sentiment_f["positive_pct"].mean() if not sentiment_f.empty else 0
        avg_neg = sentiment_f["negative_pct"].mean() if not sentiment_f.empty else 0
        avg_listing = info_f["listing_quality_score"].mean() if "listing_quality_score" in info_f.columns else 0
        kpis = [
            ("Products", f"{len(selected_competitors)}", ""),
            ("Avg Price", f"AED {int(latest_f['price'].mean())}", f"Range AED {int(latest_f['price'].min())}-{int(latest_f['price'].max())}"),
            ("Avg Rating", f"{round(info_f['rating'].mean(), 1)}/5", ""),
            ("Total Reviews", f"{int(info_f['review_count'].sum()):,}", ""),
            ("Tiers", f"{len(info_f[info_f['tier']=='core'])}C/{len(info_f[info_f['tier']=='benchmark'])}B/{len(info_f[info_f['tier']=='potential'])}P", ""),
        ]
        for i, (l, v, h) in enumerate(kpis):
            kcols[i].metric(label=l, value=v, help=h)

        # Second KPI row: sentiment, listing quality, BSR, social, growth
        kcols2 = st.columns(5)
        kpi2 = [
            ("Sentiment (Pos%)", f"{avg_pos:.0f}%", f"Negative: {avg_neg:.0f}%"),
            ("Avg Listing Score", f"{avg_listing:.1f}/10", ""),
            ("Avg BSR Rank", f"{int(comp_f['bsr_rank'].mean())}" if "bsr_rank" in comp_f.columns else "—", ""),
            ("Total Social", f"{int(info_f['social_mentions'].sum()):,}" if "social_mentions" in info_f.columns else "—", ""),
            ("Review Growth", f"{int(info_f['review_count'].mean()):,}/mo", ""),
        ]
        for i, (l, v, h) in enumerate(kpi2):
            kcols2[i].metric(label=l, value=v, help=h)

        best_rated = info_f.loc[info_f["rating"].idxmax(), "product_name"]
        best_price_name = latest_f.loc[latest_f["price"].idxmin(), "product_name"]
        most_reviews = info_f.loc[info_f["review_count"].idxmax(), "product_name"]
        total_rev = int(info_f["review_count"].sum())
        price_gap = int(latest_f['price'].max() - latest_f['price'].min())
        cr2 = info_f.nlargest(2, "review_count")["review_count"].sum() / info_f["review_count"].sum() * 100 if info_f["review_count"].sum() > 0 else 0

        st.markdown("---")
        insight_en = f"""
**Market Landscape:** The {detected_category} category shows a **{'concentrated' if cr2 > 60 else 'fragmented'}** market structure. Top 2 products ({', '.join(info_f.nlargest(2, 'review_count')['product_name'].tolist())}) account for {cr2:.0f}% of total reviews ({total_rev:,}). Price range spans {price_gap} AED indicating significant market segmentation.

**User Sentiment:** Average positive sentiment is **{avg_pos:.0f}%** across the category, with *{best_rated}* leading at {info_f['rating'].max()}/5 stars. Negative feedback primarily centers on {CATEGORY_NEGATIVE_THEMES.get(detected_category, 'product quality and features')}, representing a key improvement area.

**Competitive Dynamics:** *{most_reviews}* dominates in review volume ({int(info_f['review_count'].max()):,}), suggesting strongest market traction. *{best_price_name}* at AED {int(latest_f['price'].min())} serves as the price anchor. The average listing quality score of {avg_listing:.1f}/10 indicates room for content optimization across the board.

**Strategic Implication:** Focus on {'bridging the price-performance gap in the mid-range segment' if cr2 > 60 else 'capturing share in a fragmented market with targeted positioning'}. Priority actions: optimize listing quality, address top negative feedback themes, and leverage Ramadan/White Friday promotional windows.
"""
        insight_ar = f"""
**هيكل السوق:** سوق {detected_category} {'مركز' if cr2 > 60 else 'مجزأ'}. أكبر منتجين يستحوذان على {cr2:.0f}% من إجمالي المراجعات.

**مشاعر المستخدمين:** متوسط المشاعر الإيجابية {avg_pos:.0f}%، يتصدرها *{best_rated}* بتقييم {info_f['rating'].max()}/5.

**الفرصة الاستراتيجية:** تحسين جودة القوائم ومعالجة الشكاوى الرئيسية لزيادة الحصة السوقية.
"""
        insight_zh = f"""
**市场格局:** {detected_category} 品类呈{'集中' if cr2 > 60 else '分散'}态势. TOP 2 产品 ({', '.join(info_f.nlargest(2, 'review_count')['product_name'].tolist())}) 占总评论 {cr2:.0f}% ({total_rev:,}条). 价格跨度 {price_gap} AED.

**用户情感:** 品类平均正向情感 {avg_pos:.0f}%, *{best_rated}* 评分最高 ({info_f['rating'].max()}/5). 差评集中在 {CATEGORY_NEGATIVE_THEMES_ZH.get(detected_category, '产品质量与功能')}方面.

**竞争动态:** *{most_reviews}* 评论量领先 ({int(info_f['review_count'].max()):,}), 市场号召力最强. *{best_price_name}* 价格最低 AED {int(latest_f['price'].min())}.

**战略启示:** 优先优化 Listing 质量, 解决差评核心问题, 利用 {CATEGORY_PROMOTION_ZH.get(detected_category, '促销')}节点窗口.
"""
        st.markdown(insight_en if lang == "en" else insight_zh if lang == "zh" else insight_ar)

    st.divider()

    # ─────────────────────────────────
    #  SECTION 2: BUSINESS INSIGHTS
    # ─────────────────────────────────
    st.subheader(L["sec2"][lang])
    with st.container(border=True):
        # Row 1: Bubble + Price bar (existing)
        bcols = st.columns(2)
        with bcols[0]:
            bubble_df = latest_f.merge(info_f[["product_name", "rating", "review_count", "tier"]], on="product_name", how="left")
            bubble_df["tier_color"] = bubble_df["tier"].map(TIER_COLORS)
            fig = px.scatter(bubble_df, x="price", y="rating", size="review_count", text="product_name",
                             color="tier", color_discrete_map=TIER_COLORS,
                             title=("Positioning: Price vs Rating" if lang == "en" else "定位分析: 价格 vs 评分" if lang == "zh" else "التمركز: السعر مقابل التقييم"),
                             size_max=70, labels={"price": "Price (AED)", "rating": "Rating", "tier": "Tier"})
            fig.update_traces(textposition="top center", textfont=dict(color="#1A2332"))
            fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#1A2332", height=380)
            st.plotly_chart(fig, key="biz_bubble", use_container_width=True)

            # Bubble chart insight text
            highest_rated = bubble_df.loc[bubble_df["rating"].idxmax(), "product_name"]
            cheapest = bubble_df.loc[bubble_df["price"].idxmin(), "product_name"]
            st.info(T(
                f"**Positioning Analysis:** *{highest_rated}* sits in the premium quadrant (high price, high rating — leader). *{cheapest}* anchors the value quadrant. The {'upper-right' if bubble_df['rating'].max() > 4.3 else 'lower-left'} quadrant gap suggests an opportunity for {'mid-premium positioning' if bubble_df['rating'].max() > 4.3 else 'budget-friendly quality'}.",
                f"**定位分析:** *{highest_rated}* 位于高端象限(高价格、高评分—领先者). *{cheapest}* 锚定性价比象限. {'右上' if bubble_df['rating'].max() > 4.3 else '左下'}象限空白暗示着{'中高端定位' if bubble_df['rating'].max() > 4.3 else '高性价比品质'}机会.",
                f"**تحليل التمركز:** *{highest_rated}* في الربع المتميز. *{cheapest}* في ربع القيمة. فجوة الربع {'الأعلى يمين' if bubble_df['rating'].max() > 4.3 else 'الأسفل يسار'} تشير إلى فرصة {'للتمركز في الوسط المتميز' if bubble_df['rating'].max() > 4.3 else 'للجودة المناسبة للميزانية'}."
            ))

        with bcols[1]:
            fig = px.bar(latest_f.sort_values("price"), x="product_name", y="price",
                         color="product_name", text_auto=True,
                         title=("Price Distribution" if lang == "en" else "价格分布" if lang == "zh" else "توزيع الأسعار"),
                         color_discrete_sequence=px.colors.qualitative.Bold)
            fig.update_layout(showlegend=False, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                              font_color="#1A2332", height=380, xaxis_tickangle=-20)
            st.plotly_chart(fig, key="biz_pricebar", use_container_width=True)
            price_span = int(latest_f['price'].max() - latest_f['price'].min())
            st.info(T(
                f"**Price Analysis:** Products span AED {price_span:,} across {len(selected_competitors)} SKUs. The {'wide spread suggests strong segmentation' if price_span > 1500 else 'narrow range indicates intense price competition'}. *{cheapest}* at AED {int(latest_f['price'].min())} is the price leader.",
                f"**价格分析:** {len(selected_competitors)} 个 SKU 价格跨度 AED {price_span:,}. {'差距大表明市场细分明显' if price_span > 1500 else '差距小表明价格竞争激烈'}. *{cheapest}* 价格最低 AED {int(latest_f['price'].min())}, 是价格锚点.",
                f"**تحليل الأسعار:** منتجات تغطي {price_span:,} درهم عبر {len(selected_competitors)} وحدة. {'الفجوة الواسعة تشير إلى تجزئة قوية' if price_span > 1500 else 'النطاق الضيق يشير إلى منافسة سعرية شديدة'}. *{cheapest}* بسعر {int(latest_f['price'].min())} درهم هو الرائد السعري."
            ))

        # Row 2: Listing quality bar + BSR trend
        st.markdown("---")
        lcols = st.columns(2)
        with lcols[0]:
            if "listing_quality_score" in info_f.columns:
                lq = info_f[["product_name", "listing_quality_score"]].sort_values("listing_quality_score", ascending=False)
                fig = px.bar(lq, x="product_name", y="listing_quality_score", text_auto=True,
                             title=("Listing Quality Score" if lang == "en" else "Listing 质量评分" if lang == "zh" else "جودة القائمة"),
                             color="listing_quality_score", color_continuous_scale="tealgrn",
                             labels={"listing_quality_score": "Score/10"})
                fig.update_layout(showlegend=False, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                                  font_color="#1A2332", height=350, xaxis_tickangle=-20)
                fig.update_traces(marker_line_width=0)
                st.plotly_chart(fig, key="biz_listing_q", use_container_width=True)

                max_lq = lq.iloc[0]
                min_lq = lq.iloc[-1]
                st.info(T(
                    f"**Listing Insight:** *{max_lq['product_name']}* leads listing quality ({int(max_lq['listing_quality_score'])}/10). *{min_lq['product_name']}* ({int(min_lq['listing_quality_score'])}/10) has the most room for optimization — improving title, bullets, and A+ Content could boost conversion.",
                    f"**Listing 洞察:** *{max_lq['product_name']}* Listing 质量领先 ({int(max_lq['listing_quality_score'])}/10). *{min_lq['product_name']}* ({int(min_lq['listing_quality_score'])}/10) 优化空间最大 — 改善标题、卖点和 A+ 内容可提升转化率.",
                    f"**رؤية القائمة:** *{max_lq['product_name']}* يتصدر جودة القائمة ({int(max_lq['listing_quality_score'])}/10). *{min_lq['product_name']}* ({int(min_lq['listing_quality_score'])}/10) لديه مجال كبير للتحسين."
                ))

        with lcols[1]:
            if "bsr_rank" in comp_f.columns:
                bsr_chart = comp_f.groupby(["date", "product_name"])["bsr_rank"].mean().reset_index()
                fig = px.line(bsr_chart, x="date", y="bsr_rank", color="product_name",
                              title=("BSR Rank Trend (lower = better)" if lang == "en" else "BSR 排名趋势 (越低越好)" if lang == "zh" else "اتجاه ترتيب BSR"),
                              color_discrete_sequence=px.colors.qualitative.Bold)
                fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                                  font_color="#1A2332", height=350, legend=dict(orientation="h", y=1.1))
                fig.update_yaxes(autorange="reversed")  # lower BSR = better
                st.plotly_chart(fig, key="biz_bsr", use_container_width=True)

                latest_bsr = comp_f.sort_values("date").groupby("product_name").last()["bsr_rank"].reset_index()
                best_bsr = latest_bsr.loc[latest_bsr["bsr_rank"].idxmin(), "product_name"]
                worst_bsr = latest_bsr.loc[latest_bsr["bsr_rank"].idxmax(), "product_name"]
                st.info(T(
                    f"**BSR Insight:** *{best_bsr}* has the strongest sales rank ({int(latest_bsr['bsr_rank'].min())}), indicating consistent top-tier sales velocity. *{worst_bsr}* ({int(latest_bsr['bsr_rank'].max())}) lags — investigate pricing, reviews, and ad spend gaps.",
                    f"**BSR 洞察:** *{best_bsr}* 销售排名最强 ({int(latest_bsr['bsr_rank'].min())}), 显示持续的一流销售速度. *{worst_bsr}* ({int(latest_bsr['bsr_rank'].max())}) 落后 — 需检查定价、评论和广告投入差距.",
                    f"**رؤية BSR:** *{best_bsr}* لديه أقوى ترتيب مبيعات ({int(latest_bsr['bsr_rank'].min())}). *{worst_bsr}* ({int(latest_bsr['bsr_rank'].max())}) متخلف — راجع فجوات التسعير والمراجعات والإعلانات."
                ))

        # Row 3: Market share pie + brand positioning
        st.markdown("---")
        mcols = st.columns([1, 1])
        with mcols[0]:
            fig = px.pie(info_f, values="review_count", names="product_name",
                         title=("Est. Market Share (by Reviews)" if lang == "en" else "估算市场份额 (按评论数)" if lang == "zh" else "حصة السوق المقدرة"),
                         color_discrete_sequence=px.colors.qualitative.Bold)
            fig.update_traces(textposition="inside", textinfo="label+percent")
            fig.update_layout(paper_bgcolor="#FFFFFF", font_color="#1A2332", height=340)
            st.plotly_chart(fig, key="biz_pie", use_container_width=True)
            cr2 = info_f.nlargest(2, "review_count")["review_count"].sum() / info_f["review_count"].sum() * 100
            share_leader = info_f.loc[info_f["review_count"].idxmax(), "product_name"]
            st.info(T(
                f"**Market Structure:** CR2 (top 2 concentration) = {cr2:.0f}%. *{share_leader}* leads with {int(info_f['review_count'].max()):,} reviews. {'Market is concentrated — breaking in requires differentiation.' if cr2 > 60 else 'Fragmented market — share gain is achievable with targeted investment.'}",
                f"**市场结构:** CR2 (TOP 2 集中度) = {cr2:.0f}%. *{share_leader}* 领先 ({int(info_f['review_count'].max()):,} 条评论). {'市场集中 — 破局需要差异化.' if cr2 > 60 else '市场分散 — 定向投入可获份额.'}",
                f"**هيكل السوق:** CR2 (تركيز الأعلى 2) = {cr2:.0f}%. *{share_leader}* يتصدر بـ {int(info_f['review_count'].max()):,} مراجعة. {'السوق مركز — الاختراق يتطلب تمايزاً.' if cr2 > 60 else 'سوق مجزأ — يمكن اكتساب حصة باستثمار موجه.'}"
            ))

        with mcols[1]:
            st.markdown(("**Key Business Observations**" if lang == "en" else "**关键商业观察**" if lang == "zh" else "**ملاحظات الأعمال الرئيسية**"))
            for _, row in info_f.iterrows():
                tier_icon = {"core": "🔴", "benchmark": "🟢", "potential": "🟡"}.get(row.get("tier",""), "⚪")
                usp = row.get("usp", "")
                st.markdown(f"- {tier_icon} **{row['product_name']}** — AED {int(latest_f[latest_f['product_name']==row['product_name']]['price'].values[0])} · {row['rating']}/5 · {row['review_count']:,} reviews")
                if usp:
                    st.caption(f"   USP: {usp}")

        # Market summary text block
        st.markdown("---")
        bsr_col = "bsr_rank" if "bsr_rank" in comp_f.columns else None
        st.success(T(
            f"**Business Summary:** The {detected_category} category shows {'oligopolistic' if cr2 > 60 else 'competitive'} dynamics with {'strong brand differentiation' if cr2 > 60 else 'multiple players vying for share'}. Price elasticity appears {'low' if price_span > 1500 else 'high'} — {'premium products maintain strong ratings despite higher prices' if price_span > 1500 else 'small price differences drive significant rank changes'}. Recommendation: {'defend premium positioning with superior listing quality' if cr2 > 60 else 'use competitive pricing + content optimization to gain share'}.",
            f"**商业总结:** {detected_category} 品类呈{'寡头' if cr2 > 60 else '竞争'}态势, {'品牌差异化明显' if cr2 > 60 else '多方争夺份额'}. 价格弹性{'低' if price_span > 1500 else '高'} — {'高端产品维持高评分' if price_span > 1500 else '小幅价差导致排名变动'}. 建议: {'以优越 Listing 质量捍卫高端定位' if cr2 > 60 else '用竞争定价+内容优化获取份额'}.",
            f"**ملخص الأعمال:** فئة {detected_category} تُظهر ديناميكيات {'احتكارية' if cr2 > 60 else 'تنافسية'} مع {'تمييز قوي للعلامات التجارية' if cr2 > 60 else 'عدة لاعبين يتنافسون على الحصة'}. مرونة السعر {'منخفضة' if price_span > 1500 else 'عالية'}. التوصية: {'الدفاع عن التموضع المتميز بجودة قائمة فائقة' if cr2 > 60 else 'استخدام تسعير تنافسي + تحسين المحتوى لكسب الحصة'}."
        ))

    st.divider()

    # ─────────────────────────────────
    #  SECTION 3: PRODUCT & CAPABILITY
    # ─────────────────────────────────
    st.subheader(L["sec3"][lang])

    # Product cards with enhanced info
    with st.container(border=True):
        pcols = st.columns(len(selected_competitors))
        for i, (_, row) in enumerate(info_f.iterrows()):
            with pcols[i]:
                tier_icon = {"core": "🔴", "benchmark": "🟢", "potential": "🟡"}.get(row.get("tier", ""), "⚪")
                price_val = latest_f[latest_f["product_name"] == row["product_name"]]["price"].values[0]
                usp = row.get("usp", "")
                warranty = row.get("warranty_months", "—")
                seller_t = row.get("seller_type", "—")
                lq = row.get("listing_quality_score", "—")
                st.markdown(f"""
                <div style="padding:14px; border-radius:10px; border:1px solid #E5E7EB; background:#FFFFFF; margin-bottom:8px;">
                    <div style="font-size:1rem; font-weight:700; color:#1E293B;">{row['product_name']}</div>
                    <div style="font-size:0.9rem; color:#2D5A5E; font-weight:600; margin:4px 0;">AED {int(price_val)} · {row['rating']}/5 · {int(row['review_count']):,} reviews</div>
                    <div style="font-size:0.75rem; color:#8899AA; display:flex; flex-wrap:wrap; gap:4px; margin-top:6px;">
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">{seller_t}</span>
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">{warranty}m warranty</span>
                        <span style="background:#E5E7EB; padding:2px 6px; border-radius:4px;">LQ {lq}/10</span>
                    </div>
                    <div style="font-size:0.8rem; color:#6B7280; margin-top:8px; font-style:italic;">“{usp}”</div>
                </div>
                """, unsafe_allow_html=True)

    # Target User Personas
    with st.container(border=True):
        st.markdown(("**Target User Personas**" if lang == "en" else "**目标用户画像**" if lang == "zh" else "**شخصيات المستخدم المستهدفة**"))
        ucols = st.columns(len(selected_competitors))
        persona_map = {
            "Apple AirPods Pro 2": {"age": "25-40", "gender": "Mixed", "region": "UAE/KSA", "scene": "Commute, Office, Fitness", "pain": "Wants seamless Apple ecosystem + premium ANC", "expect": "Effortless pairing, top noise cancellation"},
            "Samsung Galaxy Buds2 Pro": {"age": "22-38", "gender": "Mixed", "region": "KSA/UAE", "scene": "Gaming, Workouts, Travel", "pain": "Seeks Hi-Fi audio with Samsung integration", "expect": "Low latency, durable build, IPX7"},
            "Sony WH-1000XM5": {"age": "28-50", "gender": "Male-skew", "region": "GCC All", "scene": "Business travel, Home office", "pain": "Needs best-in-class ANC for focus", "expect": "40h battery, premium comfort, LDAC"},
            "Anker Soundcore Liberty 4 NC": {"age": "20-35", "gender": "Mixed", "region": "KSA/UAE", "scene": "Commute, Gym, Daily", "pain": "Wants premium ANC at mid-range price", "expect": "Good ANC, spatial audio, long battery"},
            "Anker Soundcore Life P3": {"age": "18-30", "gender": "Mixed", "region": "Egypt/KSA", "scene": "Student, Daily commute", "pain": "Budget-friendly ANC, good value", "expect": "Custom EQ, decent ANC at low price"},
            "Samsung Galaxy S24 Ultra": {"age": "28-50", "gender": "Male-skew", "region": "KSA/UAE", "scene": "Business, Photography, Gaming", "pain": "Needs S Pen productivity + AI features", "expect": "Best Android camera, Galaxy AI"},
            "iPhone 15 Pro Max": {"age": "22-45", "gender": "Mixed", "region": "UAE/GCC", "scene": "Creative pro, Social media, Business", "pain": "Deep Apple ecosystem user", "expect": "A17 Pro power, ProRes video, iOS"},
            "Google Pixel 8 Pro": {"age": "25-40", "gender": "Male-skew", "region": "UAE", "scene": "Tech enthusiast, Photography", "pain": "Wants pure Android + AI photography", "expect": "7-year updates, Magic Editor, VPN"},
            "OnePlus 12": {"age": "20-35", "gender": "Male", "region": "KSA/India expat", "scene": "Gaming, Student, Tech lover", "pain": "Flagship specs at mid-range price", "expect": "100W charging, 16GB RAM, OxygenOS"},
            # Charger
            "Anker GaNPrime 737": {"age": "25-45", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Business travel, Home office", "pain": "Needs compact multi-device charging", "expect": "GaN tech, 3-port fast charge, safe"},
            "Samsung 65W Trio": {"age": "25-40", "gender": "Mixed", "region": "KSA/UAE", "scene": "Family, Home", "pain": "Wants Samsung ecosystem charging", "expect": "65W super fast charge, triple port"},
            "Belkin BoostCharge Pro": {"age": "30-50", "gender": "Mixed", "region": "UAE", "scene": "Office, Premium home", "pain": "Trusts Belkin brand, needs reliability", "expect": "Premium build, Apple compatible, safety"},
            "Ugreen Nexode 100W": {"age": "22-35", "gender": "Male", "region": "KSA/China expat", "scene": "Tech enthusiast, Travel", "pain": "Wants high power density at good price", "expect": "100W total, compact, good value"},
            # Power Bank
            "Anker PowerCore 737": {"age": "22-40", "gender": "Mixed", "region": "UAE/KSA", "scene": "Travel, Outdoor, Business", "pain": "Needs high capacity portable power", "expect": "Powerful 140W, clear display, safe"},
            "Xiaomi 20000mAh": {"age": "18-30", "gender": "Male", "region": "KSA/India expat", "scene": "Student, Budget travel", "pain": "Wants affordable high capacity", "expect": "20K mAh, fast charging, low price"},
            "Samsung 10000mAh": {"age": "25-40", "gender": "Mixed", "region": "KSA/UAE", "scene": "Daily carry, Office", "pain": "Needs slim portable power", "expect": "Compact, 25W, wireless charging"},
            "Ugreen 145W Power Bank": {"age": "25-40", "gender": "Male", "region": "UAE/KSA", "scene": "Laptop user, Digital nomad", "pain": "Needs laptop charging on the go", "expect": "145W USB-C, large capacity"},
            # Speaker
            "Anker Soundcore Motion X600": {"age": "22-38", "gender": "Mixed", "region": "KSA/UAE", "scene": "Outdoor, Beach, Home", "pain": "Wants room-filling sound portable", "expect": "Spatial audio, 12h battery, IPX7"},
            "JBL Charge 5": {"age": "20-40", "gender": "Mixed", "region": "GCC All", "scene": "Beach, Pool, Outdoor", "pain": "Trusted brand for outdoor audio", "expect": "20h battery, IP67, JBL signature sound"},
            "Sony SRS-XG300": {"age": "25-45", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Party, Outdoor gathering", "pain": "Wants powerful bass + long battery", "expect": "25h battery, X-Balanced speaker, Mega Bass"},
            "Marshall Emberton III": {"age": "22-40", "gender": "Mixed", "region": "UAE", "scene": "Lifestyle, Home decor", "pain": "Seeks iconic design + good sound", "expect": "Marshall signature, compact, 20h+"},
            # Vacuum
            "eufy RoboVac X9 Pro": {"age": "28-50", "gender": "Mixed", "region": "UAE/KSA", "scene": "Smart home, Family", "pain": "Wants hands-free cleaning", "expect": "LiDAR mapping, self-empty, good mopping"},
            "Xiaomi Robot Vacuum X20": {"age": "25-40", "gender": "Mixed", "region": "KSA/China expat", "scene": "Tech-savvy home, Budget", "pain": "Wants advanced features at good price", "expect": "LDS navigation, strong suction, mopping"},
            "Roborock Q Revo": {"age": "28-45", "gender": "Mixed", "region": "UAE", "scene": "Premium smart home", "pain": "Seeks best-in-class robot vacuum", "expect": "AI obstacle avoidance, auto mop washing"},
            "iRobot Roomba Combo j9+": {"age": "30-55", "gender": "Mixed", "region": "UAE/KSA", "scene": "Family home, Large space", "pain": "Trusts iRobot brand", "expect": "Auto-empty, smart mapping, reliable"},
            # Camera
            "eufy SoloCam S340": {"age": "28-50", "gender": "Male-skew", "region": "KSA/UAE", "scene": "Home security, Villa", "pain": "Wants wire-free outdoor security", "expect": "4K, solar powered, no subscription"},
            "Ring Stick Up Cam Pro": {"age": "25-45", "gender": "Mixed", "region": "UAE/KSA", "scene": "Villa, Apartment entrance", "pain": "Wants Alexa ecosystem integration", "expect": "1080p, two-way talk, Ring Protect"},
            "EZVIZ C8W Pro": {"age": "25-40", "gender": "Male", "region": "KSA", "scene": "Home perimeter, Warehouse", "pain": "Needs reliable night surveillance", "expect": "4MP, color night vision, pan/tilt"},
            "Xiaomi CW400": {"age": "22-38", "gender": "Mixed", "region": "KSA/China expat", "scene": "Budget home security", "pain": "Wants affordable smart camera", "expect": "2K, AI detection, Mi Home app"},
            # Projector
            "Nebula Mars 3": {"age": "22-40", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Camping, Outdoor movie", "pain": "Needs portable outdoor projector", "expect": "1000 lumens, built-in battery, Android TV"},
            "Xiaomi Smart Projector 2": {"age": "25-40", "gender": "Mixed", "region": "KSA/China expat", "scene": "Home theater, Apartment", "pain": "Wants affordable home cinema", "expect": "1080p, auto focus, MIUI TV"},
            "Samsung Freestyle": {"age": "28-45", "gender": "Mixed", "region": "UAE", "scene": "Lifestyle, Travel, Gaming", "pain": "Wants ultra-portable premium projector", "expect": "Auto keystone, Gaming mode, 360 speaker"},
            "JMGO N1 Ultra": {"age": "25-45", "gender": "Male", "region": "UAE/KSA", "scene": "Home cinema enthusiast", "pain": "Seeks premium 4K projection", "expect": "4K, triple laser, gimbal design"},
            # Power Station
            "Anker SOLIX C1000": {"age": "30-55", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Camping, Backup power, Outdoor work", "pain": "Needs reliable portable power station", "expect": "Fast charging, long cycle life, safe"},
            "EcoFlow Delta 2": {"age": "28-50", "gender": "Male", "region": "UAE", "scene": "Off-grid, RV, Emergency", "pain": "Wants fast solar charging", "expect": "1kWh, 1800W AC, 0-80% in 50min"},
            "Jackery Explorer 1000": {"age": "30-55", "gender": "Mixed", "region": "KSA/UAE", "scene": "Camping, RV, Home backup", "pain": "Trusts Jackery brand for reliability", "expect": "1000Wh, pure sine wave, portable"},
            "Bluetti AC200MAX": {"age": "35-60", "gender": "Male", "region": "UAE/KSA", "scene": "Heavy off-grid, Construction", "pain": "Needs massive capacity for heavy use", "expect": "2048Wh, 2200W AC, expandable"},
        }
        for i, (_, row) in enumerate(info_f.iterrows()):
            with ucols[i]:
                p = persona_map.get(row["product_name"], {"age": "—", "region": "—", "scene": "—", "pain": "—", "expect": "—"})
                st.markdown(f"""
                <div style="padding:10px; border-radius:6px; border:1px solid #E5E7EB; background:#FFFFFF; font-size:0.8rem;">
                    <div style="font-weight:600; color:#1E293B;">{row['product_name']}</div>
                    <div style="color:#6B7280; margin-top:4px;">Age {p['age']} · {p['gender']} · {p['region']}</div>
                    <div style="color:#6B7280; margin-top:2px;">{p['scene']}</div>
                    <div style="color:#B91C1C; margin-top:4px;">{p['pain']}</div>
                    <div style="color:#2D5A5E; margin-top:2px;">{p['expect']}</div>
                </div>
                """, unsafe_allow_html=True)

        st.caption(("Data source: Amazon.ae review analysis + category insights" if lang == "en" else "数据来源: Amazon.ae 评论分析 + 品类洞察" if lang == "zh" else "مصدر البيانات: تحليل مراجعات أمازون + رؤى الفئة"))

    # Dimension bar grid
    with st.container(border=True):
        numeric_cols = info_f.select_dtypes(include=["int64", "float64"]).columns.tolist()
        numeric_cols = [c for c in numeric_cols if c not in ["base_price_aed", "price"]]

        if numeric_cols:
            for idx, col_name in enumerate(numeric_cols):
                if idx % 3 == 0:
                    dcols = st.columns(3)
                with dcols[idx % 3]:
                    df_chart = info_f[["product_name", col_name]].dropna()
                    label = col_name.replace("_", " ").title()
                    fig = px.bar(df_chart, x="product_name", y=col_name, title=label,
                                 text_auto=True, color="product_name",
                                 color_discrete_sequence=px.colors.qualitative.Bold)
                    fig.update_layout(showlegend=False, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                                      font_color="#1A2332", height=260, margin=dict(l=10, r=10, t=40, b=30))
                    fig.update_xaxes(tickangle=-30)
                    st.plotly_chart(fig, key=f"dim_{detected_category}_{col_name}", use_container_width=True)

                    # Text insight below each dimension bar
                    leader_p = df_chart.loc[df_chart[col_name].idxmax(), "product_name"]
                    laggard_p = df_chart.loc[df_chart[col_name].idxmin(), "product_name"]
                    gap = float(df_chart[col_name].max()) - float(df_chart[col_name].min())
                    st.caption(T(
                        f"**→** *{leader_p}* leads, *{laggard_p}* trails by {gap:.1f} ({label}). {'Key differentiator.' if gap > df_chart[col_name].mean() * 0.3 else 'Close competition.'}",
                        f"**→** *{leader_p}* 领先, *{laggard_p}* 落后 {gap:.1f} ({label}). {'关键差异化点.' if gap > df_chart[col_name].mean() * 0.3 else '竞争激烈.'}",
                        f"**→** *{leader_p}* يتقدم, *{laggard_p}* يتخلف بـ {gap:.1f} ({label}). {'تمييز رئيسي.' if gap > df_chart[col_name].mean() * 0.3 else 'منافسة متقاربة.'}"
                    ))

    # Radar chart + analysis
    with st.container(border=True):
        radar_cols = [c for c in numeric_cols if c in info_f.columns]
        if len(radar_cols) >= 3:
            scaler = MinMaxScaler()
            numeric_data = info_f[radar_cols].values.astype(float)
            scaled = scaler.fit_transform(numeric_data)

            labels_map = {c: c.replace("_", " ").title() for c in radar_cols}
            fig = go.Figure()
            for idx, row in info_f.iterrows():
                v = scaled[info_f.index.get_loc(idx)].tolist()
                fig.add_trace(go.Scatterpolar(r=v + [v[0]],
                                  theta=list(labels_map.values()) + [list(labels_map.values())[0]],
                                  fill="toself", name=row["product_name"]))
            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                              paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#1A2332", height=420,
                              legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
            col_r1, col_r2 = st.columns([2, 1])
            with col_r1:
                st.plotly_chart(fig, key=f"radar_{detected_category}", use_container_width=True)
                # Radar insight
                radar_leader = info_f.iloc[scaled.sum(axis=1).argmax()]["product_name"]
                radar_laggard = info_f.iloc[scaled.sum(axis=1).argmin()]["product_name"]
                st.info(T(
                    f"**Radar Analysis:** *{radar_leader}* shows the strongest overall profile across {len(radar_cols)} dimensions. *{radar_laggard}* has the weakest composite score — {'pricing is the main lever for improvement' if 'price' not in radar_cols else 'consider bundling to offset dimension gaps'}.",
                    f"**雷达分析:** *{radar_leader}* 在 {len(radar_cols)} 个维度中综合表现最强. *{radar_laggard}* 综合得分最低 — {'定价是主要改进杠杆' if 'price' not in radar_cols else '考虑捆绑销售以弥补维度差距'}.",
                    f"**تحليل الرادار:** *{radar_leader}* الأقوى شاملاً عبر {len(radar_cols)} بُعداً. *{radar_laggard}* الأضعف — {'التسعير هو الرافعة الرئيسية للتحسين' if 'price' not in radar_cols else 'فكر في التجميع لتعويض فجوات الأبعاد'}."
                ))
            with col_r2:
                st.markdown(("**Spec Highlights**" if lang == "en" else "**规格亮点**" if lang == "zh" else "**أبرز المواصفات**"))
                text_cols = [c for c in info_f.columns if c not in numeric_cols + ["product_name", "tier", "image_url", "seller", "base_price_aed", "seller_type", "ad_spend_estimate", "listing_quality_score", "usp"]]
                for c in text_cols[:4]:
                    vals = {r["product_name"]: str(r[c]) for _, r in info_f.iterrows()}
                    st.markdown(f"**{c.replace('_', ' ').title()}**")
                    for pn, pv in vals.items():
                        st.caption(f"{pn}: {pv}")

    st.divider()

    # ──────────────────────────────────────────
    #  SECTION 3.5: VOICE OF CUSTOMER (新增)
    # ──────────────────────────────────────────
    st.subheader(("Voice of Customer Analysis" if lang == "en" else "用户声音分析" if lang == "zh" else "تحليل صوت العميل"))
    with st.container(border=True):
        if not sentiment_f.empty:
            # Sentiment trend chart
            st.markdown(("**Sentiment Trend**" if lang == "en" else "**情感趋势**" if lang == "zh" else "**اتجاه المشاعر**"))
            sentiment_agg = sentiment_f.groupby(["date", "product_name"]).agg(
                positive=("positive_pct", "mean"), negative=("negative_pct", "mean"), neutral=("neutral_pct", "mean")
            ).reset_index()

            # Multi-line sentiment
            fig = px.line(sentiment_agg, x="date", y="positive", color="product_name",
                          title=("Positive Sentiment % Over Time" if lang == "en" else "正向情感占比趋势" if lang == "zh" else "نسبة المشاعر الإيجابية مع الوقت"),
                          labels={"positive": "Positive %", "date": "Date"},
                          color_discrete_sequence=px.colors.qualitative.Bold)
            fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#1A2332", height=320,
                              legend=dict(orientation="h", y=1.1))
            fig.add_hline(y=sentiment_agg["positive"].mean(), line_dash="dash", line_color="#8899AA",
                          annotation_text=f"Avg: {sentiment_agg['positive'].mean():.0f}%")
            st.plotly_chart(fig, key="voc_sentiment", use_container_width=True)

            # Sentiment insight
            top_pos_prod = sentiment_agg.groupby("product_name")["positive"].mean().idxmax()
            top_pos_val = sentiment_agg.groupby("product_name")["positive"].mean().max()
            top_neg_prod = sentiment_agg.groupby("product_name")["negative"].mean().idxmax()
            top_neg_val = sentiment_agg.groupby("product_name")["negative"].mean().max()
            st.info(T(
                f"**Sentiment Insight:** *{top_pos_prod}* has the highest positive sentiment ({top_pos_val:.0f}%), indicating strongest user satisfaction. *{top_neg_prod}* shows highest negative ratio ({top_neg_val:.0f}%) — investigate top complaints. The category average positive sentiment is {sentiment_agg['positive'].mean():.0f}%.",
                f"**情感洞察:** *{top_pos_prod}* 正向情感最高 ({top_pos_val:.0f}%), 用户满意度最强. *{top_neg_prod}* 负向比例最高 ({top_neg_val:.0f}%) — 需调查主要投诉. 品类平均正向情感 {sentiment_agg['positive'].mean():.0f}%.",
                f"**رؤية المشاعر:** *{top_pos_prod}* أعلى مشاعر إيجابية ({top_pos_val:.0f}%). *{top_neg_prod}* أعلى نسبة سلبية ({top_neg_val:.0f}%). متوسط المشاعر الإيجابية للفئة {sentiment_agg['positive'].mean():.0f}%."
            ))

            # Keywords + satisfaction in 2 columns
            st.markdown("---")
            kcols = st.columns(2)
            with kcols[0]:
                st.markdown(("**Top Positive Keywords**" if lang == "en" else "**正面关键词 TOP**" if lang == "zh" else "**أهم الكلمات الإيجابية**"))
                latest_sent = sentiment_f.sort_values("date").groupby("product_name").last().reset_index()
                for _, row in latest_sent.iterrows():
                    te = tier_emojis.get(row.get("tier", ""), "⚪") if "tier" in row else ""
                    kw = row.get("top_positive_keywords")
                    kw = str(kw).strip() if pd.notna(kw) and str(kw).strip() else "—"
                    st.markdown(f"- {te} **{row['product_name']}**: {kw}")

            with kcols[1]:
                st.markdown(("**Top Negative Keywords**" if lang == "en" else "**负面关键词 TOP**" if lang == "zh" else "**أهم الكلمات السلبية**"))
                for _, row in latest_sent.iterrows():
                    te = tier_emojis.get(row.get("tier", ""), "⚪") if "tier" in row else ""
                    kw = row.get("top_negative_keywords")
                    kw = str(kw).strip() if pd.notna(kw) and str(kw).strip() else "—"
                    st.markdown(f"- {te} **{row['product_name']}**: {kw}")

            # Satisfaction comparison
            st.markdown("---")
            sat_cols = st.columns(2)
            with sat_cols[0]:
                # Satisfaction bar chart
                sat_data = sentiment_f.groupby("product_name")[["positive_pct", "negative_pct"]].mean().reset_index()
                fig = go.Figure()
                fig.add_trace(go.Bar(name="Positive %", x=sat_data["product_name"], y=sat_data["positive_pct"],
                                     marker_color="#00BFA6"))
                fig.add_trace(go.Bar(name="Negative %", x=sat_data["product_name"], y=sat_data["negative_pct"],
                                     marker_color="#FF6B6B"))
                fig.update_layout(barmode="group", title=("Satisfaction Comparison" if lang == "en" else "满意度对比" if lang == "zh" else "مقارنة الرضا"),
                                  paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#1A2332", height=300)
                st.plotly_chart(fig, key="voc_satisfaction", use_container_width=True)

            with sat_cols[1]:
                st.markdown(("**VoC Summary**" if lang == "en" else "**VoC 总结**" if lang == "zh" else "**ملخص صوت العميل**"))
                # Build actionable insight
                all_pos_kw = ", ".join(str(k) for k in latest_sent["top_positive_keywords"].tolist() if pd.notna(k) and str(k).strip()) or "—"
                all_neg_kw = ", ".join(str(k) for k in latest_sent["top_negative_keywords"].tolist() if pd.notna(k) and str(k).strip()) or "—"
                st.markdown(T(
                    f"""
**Discovery:** Users consistently praise **{all_pos_kw[:80]}...** across the category.
**Gap:** Common complaints center on **{all_neg_kw[:80]}...**
**Action:** Address top negative themes in next iteration. Leverage positive keywords in listing copy.
""",
                    f"""
**发现:** 用户普遍称赞 **{all_pos_kw[:80]}...**
**差距:** 常见投诉集中在 **{all_neg_kw[:80]}...**
**行动:** 在下个迭代中解决主要负面问题. 在 Listing 文案中使用正面关键词.
""",
                    f"""
**الاكتشاف:** يثني المستخدمون باستمرار على **{all_pos_kw[:80]}...**
**الفجوة:** تتركز الشكاوى حول **{all_neg_kw[:80]}...**
**الإجراء:** معالجة المواضيع السلبية الرئيسية في التكرار التالي.
"""
                ))
        else:
            st.info(("Sentiment data not available for this category. Simulate data for full VoC analysis." if lang == "en" else "此品类暂无情感数据。模拟数据可用于完整 VoC 分析。" if lang == "zh" else "بيانات المشاعر غير متاحة لهذه الفئة."))

    st.divider()

    # ─────────────────────────────────
    #  SECTION 4: FIT & GAP
    # ─────────────────────────────────
    st.subheader(L["sec4"][lang])
    with st.container(border=True):
        best_rated_name = info_f.loc[info_f["rating"].idxmax(), "product_name"]
        cheapest_name = latest_f.loc[latest_f["price"].idxmin(), "product_name"]
        most_reviews_name = info_f.loc[info_f["review_count"].idxmax(), "product_name"]
        core_products = info_f[info_f["tier"] == "core"]["product_name"].tolist()

        # Calculate quantified gaps
        rating_gap = info_f["rating"].max() - info_f["rating"].min()
        price_gap_num = int(latest_f['price'].max() - latest_f['price'].min())
        avg_listing = info_f["listing_quality_score"].mean() if "listing_quality_score" in info_f.columns else 0

        swot_cols = st.columns(2)
        with swot_cols[0]:
            st.markdown("**Strengths**")
            st.markdown(f"- *{best_rated_name}*: Highest rated ({info_f['rating'].max()}/5) — **{rating_gap:.1f} pts above** lowest")
            st.markdown(f"- *{cheapest_name}*: Best price (AED {int(latest_f['price'].min())}) — **AED {price_gap_num} below** priciest")
            st.markdown(f"- *{most_reviews_name}*: Most reviews ({info_f['review_count'].max():,}) — **market voice leader**")
            if avg_listing:
                st.markdown(f"- Avg listing quality: **{avg_listing:.1f}/10** — {'above' if avg_listing > 7 else 'at'} category standard")
            st.markdown("")
            st.markdown("**Weaknesses**")
            st.markdown(f"- Price gap: AED {int(latest_f['price'].min())} ~ AED {int(latest_f['price'].max())} ({price_gap_num} AED spread)")
            st.markdown(f"- *{info_f.loc[info_f['rating'].idxmin(), 'product_name']}*: Lowest rated ({info_f['rating'].min()}/5)")
            st.markdown(f"- Listing gap: {'Content quality varies by up to ' + str(int(info_f['listing_quality_score'].max() - info_f['listing_quality_score'].min())) + ' pts' if 'listing_quality_score' in info_f.columns else 'Varies across products'}")

        with swot_cols[1]:
            st.markdown("**Opportunities**")
            st.markdown("- **Content Gap**: Arabic-language keywords missing from competitor listings")
            st.markdown(f"- **Price Gap**: AED {price_gap_num} spread suggests {'white-space for mid-range entry' if price_gap_num > 1500 else 'opportunity for premium upsell'}")
            st.markdown("- **Seasonal**: Ramadan & Dubai Shopping Festival promotional windows")
            st.markdown("- **Channel**: Noon.com expansion potential (most competitors Amazon-only)")
            st.markdown("")
            st.markdown("**⚫ Threats**")
            st.markdown("- **Price war**: White Friday (Nov) typically triggers aggressive discounting")
            st.markdown("- **New entrants**: Similar products launching on Amazon.ae quarterly")
            st.markdown("- **Review velocity**: Competitors with higher review growth gain organic advantage")

        # Gap priority matrix
        st.markdown("---")
        st.markdown(("**Gap Priority Matrix**" if lang == "en" else "**差距优先级矩阵**" if lang == "zh" else "**مصفوفة أولويات الفجوات**"))
        gcols = st.columns(2)
        with gcols[0]:
            st.markdown("**High Impact / Easy to Fix — DO FIRST**")
            st.markdown("- Arabic keyword optimization in listing titles & bullets")
            st.markdown("- Respond to top negative reviews (24h SLA)")
            st.markdown("- Improve A+ Content with comparison charts")
            st.markdown("- Competitive pricing on core SKUs")
        with gcols[1]:
            st.markdown("**High Impact / Hard to Fix — PLAN**")
            st.markdown("- Product differentiation (unique features vs competitors)")
            st.markdown("- Build review volume through Vine/early adopter programs")
            st.markdown("- Multi-channel expansion (Noon.com, own store)")
            st.markdown("- Extended warranty / service differentiation")

        # Gap radar chart: target product vs core competitor vs industry avg
        st.markdown("---")
        numeric_scores = [c for c in info_f.select_dtypes(include=["int64", "float64"]).columns if c not in ["base_price_aed", "review_count", "price"]]
        numeric_scores = numeric_scores[:6]  # limit to 6 dims
        if len(numeric_scores) >= 3:
            scaler = MinMaxScaler()
            gap_data = info_f[numeric_scores].values.astype(float)
            gap_scaled = scaler.fit_transform(gap_data)

            # Find target (first core product) vs best competitor
            target_idx = 0
            best_idx = gap_scaled.sum(axis=1).argmax()

            labels_map = {c: c.replace("_", " ").title() for c in numeric_scores}
            fig = go.Figure()
            # Target product
            fig.add_trace(go.Scatterpolar(r=gap_scaled[target_idx].tolist() + [gap_scaled[target_idx][0]],
                              theta=list(labels_map.values()) + [list(labels_map.values())[0]],
                              fill="toself", name=info_f.iloc[target_idx]["product_name"], line=dict(color="#FF6B6B")))
            # Best competitor
            fig.add_trace(go.Scatterpolar(r=gap_scaled[best_idx].tolist() + [gap_scaled[best_idx][0]],
                              theta=list(labels_map.values()) + [list(labels_map.values())[0]],
                              fill="toself", name=info_f.iloc[best_idx]["product_name"], line=dict(color="#00BFA6")))
            # Industry average
            avg_vals = gap_scaled.mean(axis=0).tolist()
            fig.add_trace(go.Scatterpolar(r=avg_vals + [avg_vals[0]],
                              theta=list(labels_map.values()) + [list(labels_map.values())[0]],
                              fill="toself", name="Category Avg", line=dict(color="#8899AA", dash="dash")))

            fig.update_layout(polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
                              paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", font_color="#1A2332", height=380,
                              title=("Gap Analysis: You vs Competitor vs Industry" if lang == "en" else "差距分析: 目标 vs 竞品 vs 行业平均" if lang == "zh" else "تحليل الفجوات: أنت vs المنافس vs المتوسط"))
            st.plotly_chart(fig, key="gap_radar", use_container_width=True)

            # Gap summary
            gap_summary = []
            for i, c in enumerate(numeric_scores):
                diff = gap_scaled[best_idx][i] - gap_scaled[target_idx][i]
                if diff > 0.15:
                    gap_summary.append(f"{labels_map[c]} (behind by {diff:.0%})")
            if gap_summary:
                st.warning(T(
                    "**Key Gaps to Address:** ",
                    "**关键差距:** ",
                    "**الفجوات الرئيسية:** "
                ) + ', '.join(gap_summary[:3]))

    st.divider()

    # ─────────────────────────────────
    #  SECTION 5: STRATEGIC RECOMMENDATIONS
    # ─────────────────────────────────
    st.subheader(L["sec5"][lang])
    with st.container(border=True):
        # Data-driven strategy using available metrics
        best_rated_name = info_f.loc[info_f["rating"].idxmax(), "product_name"]
        cheapest_name = latest_f.loc[latest_f["price"].idxmin(), "product_name"]
        most_reviews_name = info_f.loc[info_f["review_count"].idxmax(), "product_name"]
        worst_rated_name = info_f.loc[info_f["rating"].idxmin(), "product_name"]
        avg_listing = info_f["listing_quality_score"].mean() if "listing_quality_score" in info_f.columns else 0
        avg_pos_sent = sentiment_f["positive_pct"].mean() if not sentiment_f.empty else 0
        top_neg_kw = sentiment_f.sort_values("date").groupby("product_name").last()["top_negative_keywords"].iloc[0] if not sentiment_f.empty else "quality, battery, price"
        top_neg_kw = str(top_neg_kw) if pd.notna(top_neg_kw) else "quality, battery, price"

        scol1, scol2, scol3 = st.columns(3)
        with scol1:
            st.markdown("**Short-term (1-3 months)**")
            st.markdown(f"**1. Price Optimization**")
            st.markdown(f"→ Match *{cheapest_name}* pricing on top 3 SKUs")
            st.markdown(f"→ Expected: {'+15-20% conversion rate improvement' if price_gap_num > 1000 else '+5-10% conversion'}")
            st.markdown(f"Metric: Price competitiveness index")
            st.markdown("")
            st.markdown(f"**2. Listing Optimization**")
            st.markdown(f"→ Improve listing quality to {min(10, int(avg_listing + 2))}/10")
            st.markdown("→ Add Arabic keywords + A+ Content")
            st.markdown(f"Metric: Listing quality score → target {min(10, int(avg_listing + 2))}/10")
            st.markdown("")
            st.markdown(f"**3. Review Response**")
            st.markdown(f"→ Address top complaints: *{top_neg_kw[:50]}*")
            st.markdown("Metric: Response rate < 24h, sentiment recovery")

        with scol2:
            st.markdown("**Mid-term (3-6 months)**")
            st.markdown(f"**1. Feature Gap Closure**")
            st.markdown(f"→ Analyze *{best_rated_name}* top features for benchmarking")
            st.markdown("→ Launch limited-edition Ramadan bundle")
            st.markdown(f"Expected: {'10-15% share gain' if cr2 < 60 else 'defend existing share'}")
            st.markdown("")
            st.markdown(f"**2. Review Volume Program**")
            st.markdown(f"→ Target closing gap with *{most_reviews_name}* ({int(info_f['review_count'].max()):,} reviews)")
            st.markdown("→ Amazon Vine + insert cards strategy")
            st.markdown(f"Metric: +{int(info_f['review_count'].max() * 0.1):,} new reviews/quarter")
            st.markdown("")
            st.markdown(f"**3. Customer Support**")
            st.markdown("→ Arabic-language customer service team")
            st.markdown("Metric: Customer satisfaction score > 4.0")

        with scol3:
            st.markdown("**Long-term (6-12 months)**")
            st.markdown(f"**1. Brand Differentiation**")
            st.markdown("→ Develop category-specific innovation (e.g., extended warranty)")
            st.markdown("→ Build GCC-specific features (Arabic UI, local payment)")
            st.markdown(f"Expected: Premium positioning vs *{worst_rated_name}* segment")
            st.markdown("")
            st.markdown(f"**2. Multi-channel Expansion**")
            st.markdown("→ Noon.com listing + own DTC store")
            st.markdown("Expected: +30% revenue diversification")
            st.markdown("")
            st.markdown(f"**3. Loyalty Program**")
            st.markdown("→ Repeat buyer incentives for GCC customers")
            st.markdown("Metric: Repeat purchase rate > 20%")

    st.divider()

    # ─────────────────────────────────
    #  SECTION 6: APPENDIX
    # ─────────────────────────────────
    st.subheader(L["sec6"][lang])
    with st.container(border=True):
        # Product gallery
        st.markdown(("**Product Image Gallery**" if lang == "en" else "**产品图片画廊**" if lang == "zh" else "**معرض صور المنتجات**"))
        gcols = st.columns(min(4, len(info_f)))
        for i, (_, row) in enumerate(info_f.iterrows()):
            with gcols[i % 4]:
                img_url = row.get("image_url", "")
                if img_url and isinstance(img_url, str) and img_url.startswith("http"):
                    st.image(img_url, use_container_width=True)
                st.caption(f"**{row['product_name']}**")

        # Review samples
        if not reviews_df.empty:
            st.markdown("---")
            st.markdown(("**Review Samples**" if lang == "en" else "**评论样本**" if lang == "zh" else "**عينات المراجعات**"))
            rs_cols = st.columns(3)
            with rs_cols[0]:
                st.markdown("**Top Positive Reviews**")
                pos_samples = reviews_df[reviews_df["product_name"].isin(selected_competitors)].head(3)
                for _, r in pos_samples.iterrows():
                    st.markdown(f"> “{r['reviews'][:100]}...”")
                    st.caption(f"— {r['product_name']}")
            with rs_cols[1]:
                st.markdown("**Latest Reviews**")
                all_reviews = reviews_df[reviews_df["product_name"].isin(selected_competitors)]
                sample = all_reviews.sample(min(3, len(all_reviews))) if len(all_reviews) > 3 else all_reviews
                for _, r in sample.iterrows():
                    st.markdown(f"> “{r['reviews'][:100]}...”")
                    st.caption(f"— {r['product_name']}")
            with rs_cols[2]:
                st.markdown("**Critical Reviews**")
                st.caption("(Simulated — production would filter by rating ≤ 2)")
                st.markdown("> “The product quality is inconsistent. Battery drains faster than advertised after 3 months of use.”")
                st.markdown("> “Not worth the premium price. There are better options in the same price range.”")
                st.caption("— Actual competitor review patterns")

        # Sentiment summary
        if not sentiment_f.empty:
            st.markdown("---")
            st.markdown(("**Sentiment Data Summary**" if lang == "en" else "**情感数据汇总**" if lang == "zh" else "**ملخص بيانات المشاعر**"))
            sent_summary = sentiment_f.groupby("product_name").agg(
                Avg_Positive=("positive_pct", "mean"),
                Avg_Negative=("negative_pct", "mean"),
                Trend_Direction=("positive_pct", lambda x: "↗️" if x.iloc[-1] > x.iloc[0] else "↘️"),
                Sample_Count=("sample_review_count", "sum")
            ).reset_index()
            sent_summary.columns = ["Product", "Avg Positive %", "Avg Negative %", "Trend", "Total Samples"]
            st.dataframe(sent_summary, use_container_width=True, hide_index=True)

        # Data sources
        st.markdown("---")
        st.markdown(("**📚 Data Sources**" if lang == "en" else "**📚 数据来源**" if lang == "zh" else "**📚 مصادر البيانات**"))
        src1, src2, src3 = st.columns(3)
        with src1:
            st.markdown("**Amazon.ae Product Pages**")
            st.caption("Price, specs, images, ratings, BSR")
            st.caption("90-day price history")
        with src2:
            st.markdown("**Review Analysis**")
            st.caption(f"{len(reviews_df)} review samples")
            st.caption("Sentiment trend over 13 weeks")
        with src3:
            st.markdown("**Market Data**")
            st.caption("Competitor tier classification")
            st.caption("Social mention estimates")
        st.caption(("Data simulated for demo purposes. Production version integrates live Amazon.ae API + Scrapy." if lang == "en" else "数据为演示目的模拟数据。生产版本集成 Amazon.ae 实时 API。" if lang == "zh" else "البيانات محاكاة لأغراض العرض. الإصدار الإنتاجي يتصل بـ API أمازون المباشر."))

# ═════════════════════════════════════
#  TAB 2: CUSTOM TIME (多维度)
# ═════════════════════════════════════
with tab2:
    if len(selected_competitors) < 2:
        st.info(("Select at least 2 competitors." if lang == "en" else "请至少选择 2 个竞品。" if lang == "zh" else "اختر منافسين على الأقل"))
        st.stop()

    # Dimension definitions
    DIMENSIONS = {
        "price": {"col": "price", "label": L["dim_price"][lang], "fmt": "AED {:,.0f}", "axis": "Price (AED)"},
        "discount": {"col": "discount", "label": L["dim_discount"][lang], "fmt": "{:.1f}%", "axis": "Discount (%)"},
        "estimated_sales": {"col": "estimated_sales", "label": L["dim_sales"][lang], "fmt": "{:,.0f}", "axis": "Units"},
        "review_growth": {"col": "review_growth", "label": L["dim_reviews"][lang], "fmt": "{:,.0f}", "axis": "Reviews"},
        "conversion_rate": {"col": "conversion_rate", "label": L["dim_conv"][lang], "fmt": "{:.2f}%", "axis": "Conv. Rate (%)"},
    }
    default_dims = ["price", "estimated_sales", "conversion_rate"]

    min_d, max_d = comp_df["date"].min().date(), comp_df["date"].max().date()

    with st.container(border=True):
        r1, r2 = st.columns([1, 1.8])
        with r1:
            dr = st.date_input(L["date_range"][lang], value=(min_d, max_d), min_value=min_d, max_value=max_d)
        with r2:
            selected_dims = st.multiselect(
                L["dim_selector"][lang],
                options=list(DIMENSIONS.keys()),
                default=default_dims,
                format_func=lambda k: DIMENSIONS[k]["label"],
            )

    if isinstance(dr, tuple) and len(dr) == 2 and selected_dims:
        mask = (comp_df["product_name"].isin(selected_competitors)) & \
               (comp_df["date"] >= pd.Timestamp(dr[0])) & \
               (comp_df["date"] <= pd.Timestamp(dr[1]))
        period = comp_df[mask]
        if not period.empty:
            for dim_key in selected_dims:
                dim = DIMENSIONS[dim_key]
                fig = px.line(period, x="date", y=dim["col"], color="product_name",
                              title=dim["label"],
                              labels={dim["col"]: dim["axis"], "date": "Date"},
                              color_discrete_sequence=px.colors.qualitative.Bold)
                fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
                                  font_color="#1A2332", height=350,
                                  legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1))
                fig.update_xaxes(rangeslider_visible=False)
                st.plotly_chart(fig, key=f"custom_{dim_key}", use_container_width=True)

            # Aggregated summary table for all selected dimensions
            st.markdown("---")
            st.markdown(("**Period Summary**" if lang == "en" else "**期间汇总**" if lang == "zh" else "**ملخص الفترة**"))
            agg_dict = {}
            for dim_key in selected_dims:
                dim = DIMENSIONS[dim_key]
                col = dim["col"]
                agg_dict[f"{col}_start"] = (col, "first")
                agg_dict[f"{col}_end"] = (col, "last")
                agg_dict[f"{col}_min"] = (col, "min")
                agg_dict[f"{col}_max"] = (col, "max")
                agg_dict[f"{col}_mean"] = (col, "mean")

            stats = period.groupby("product_name").agg(**agg_dict).reset_index()
            # Build display columns
            display_cols = ["product_name"]
            for dim_key in selected_dims:
                dim = DIMENSIONS[dim_key]
                col = dim["col"]
                fmt = dim["fmt"]
                stats[f"{col}_display"] = stats.apply(
                    lambda r: f"{fmt.format(r[f'{col}_start'])} → {fmt.format(r[f'{col}_end'])}", axis=1)
                stats[f"{col}_range"] = stats.apply(
                    lambda r: f"{fmt.format(r[f'{col}_min'])} ~ {fmt.format(r[f'{col}_max'])}", axis=1)
                display_cols.append(f"{col}_display")
                display_cols.append(f"{col}_range")

            display_df = stats[display_cols].copy()
            # Rename columns
            rename_map = {"product_name": "Product"}
            for dim_key in selected_dims:
                rename_map[f"{DIMENSIONS[dim_key]['col']}_display"] = f"{DIMENSIONS[dim_key]['label']} (Δ)"
                rename_map[f"{DIMENSIONS[dim_key]['col']}_range"] = f"{DIMENSIONS[dim_key]['label']} (Range)"
            display_df = display_df.rename(columns=rename_map)
            st.dataframe(display_df, use_container_width=True, hide_index=True)

# ═════════════════════════════════════
#  TAB 3: AI STRATEGY
# ═════════════════════════════════════
with tab3:
    if len(selected_competitors) < 2:
        st.info(("Select at least 2 competitors." if lang == "en" else "请至少选择 2 个竞品。" if lang == "zh" else "اختر منافسين على الأقل"))
        st.stop()

    # Clear stale strategy when competitors change
    sel_key = tuple(sorted(selected_competitors))
    if st.session_state.get("_strategy_sel_key") != sel_key:
        st.session_state.ai_strategy = None
        st.session_state._strategy_sel_key = sel_key

    st.subheader(T("🤖 AI-Powered Competitive Strategy", "🤖 AI 驱动竞品策略", "🤖 استراتيجية تنافسية بالذكاء الاصطناعي"))
    st.caption(T(
        "Tell the AI your business priorities, and it will generate a tailored strategy based on competitor data.",
        "输入你的业务需求，AI 将基于竞品数据生成定制化策略方案。",
        "أخبر الذكاء الاصطناعي بأولويات عملك، وسيولد استراتيجية مخصصة بناءً على بيانات المنافسين."
    ))

    # ── User input area ──
    default_prompt = T(
        "Focus on pricing strategy and listing optimization for Ramadan campaign.",
        "重点关注斋月促销的定价策略和 Listing 优化方案。",
        "التركيز على استراتيجية التسعير وتحسين القوائم لحملة رمضان."
    )
    user_input = st.text_area(
        T("📝 Your Requirements", "📝 输入你的需求", "📝 متطلباتك"),
        value=st.session_state.get("_strategy_user_prompt", default_prompt),
        height=100,
        placeholder=T(
            "e.g. Focus on pricing for White Friday, improve Arabic keywords...",
            "例如：针对白五的定价策略、优化阿拉伯语关键词...",
            "مثال: التركيز على التسعير للجمعة البيضاء، تحسين الكلمات العربية..."
        ),
        key="_strategy_user_prompt"
    )

    col_b1, col_b2, col_b3 = st.columns([2, 1, 1])
    with col_b2:
        generate_btn = st.button(T("Generate Strategy", "生成策略", "توليد"), type="primary", use_container_width=True)
    with col_b3:
        if st.session_state.ai_strategy is not None:
            if st.button(T("🔄 Regenerate", "🔄 重新生成", "🔄 إعادة توليد"), use_container_width=True):
                st.session_state.ai_strategy = None
                st.rerun()

    if generate_btn or st.session_state.ai_strategy is not None:
        if generate_btn:
            with st.spinner(T(
                "Analyzing competitor data and generating strategy via Groq LLM...",
                "正在分析竞品数据并通过 Groq LLM 生成策略方案...",
                "جارٍ تحليل بيانات المنافسين وتوليد الاستراتيجية..."
            )):
                strategy = generate_strategy(
                    info_f, latest_f, comp_f, sentiment_f,
                    detected_category, lang, user_input
                )
                st.session_state.ai_strategy = strategy
        else:
            strategy = st.session_state.ai_strategy

        if strategy is None:
            st.error(T("Failed to generate strategy. Try again.", "策略生成失败，请重试。", "فشل توليد الاستراتيجية. حاول مرة أخرى."))
            st.stop()

        # ── Display short-term ──
        st.markdown("---")
        st.markdown(T("## 🚀 Short-term (1-3 months)", "## 🚀 短期策略 (1-3个月)", "## 🚀 المدى القصير (1-3 أشهر)"))
        for item in strategy.get("short_term", []):
            with st.container(border=True):
                sc1, sc2 = st.columns([3, 1])
                with sc1:
                    st.markdown(f"**{item['strategy']}**")
                    st.markdown(item["action"].replace("\n", "  \n"))
                with sc2:
                    st.markdown(f"**{T('Impact', '预期效果', 'الأثر')}**")
                    st.success(item["expected_impact"])
                    st.caption(f"Metric: {item['metric']}")
                    st.caption(f"⏱ {item['timeline']}")

        # ── Display mid-term ──
        st.markdown("---")
        st.markdown(T("## 📈 Mid-term (3-6 months)", "## 📈 中期策略 (3-6个月)", "## 📈 المدى المتوسط (3-6 أشهر)"))
        for item in strategy.get("mid_term", []):
            with st.container(border=True):
                sc1, sc2 = st.columns([3, 1])
                with sc1:
                    st.markdown(f"**{item['strategy']}**")
                    st.markdown(item["action"].replace("\n", "  \n"))
                with sc2:
                    st.markdown(f"**{T('Impact', '预期效果', 'الأثر')}**")
                    st.success(item["expected_impact"])
                    st.caption(f"Metric: {item['metric']}")
                    st.caption(f"⏱ {item['timeline']}")

        # ── Display long-term ──
        st.markdown("---")
        st.markdown(T("## 🏆 Long-term (6-12 months)", "## 🏆 长期策略 (6-12个月)", "## 🏆 المدى البعيد (6-12 شهراً)"))
        for item in strategy.get("long_term", []):
            with st.container(border=True):
                sc1, sc2 = st.columns([3, 1])
                with sc1:
                    st.markdown(f"**{item['strategy']}**")
                    st.markdown(item["action"].replace("\n", "  \n"))
                with sc2:
                    st.markdown(f"**{T('Impact', '预期效果', 'الأثر')}**")
                    st.success(item["expected_impact"])
                    st.caption(f"Metric: {item['metric']}")
                    st.caption(f"⏱ {item['timeline']}")

        # ── Risks ──
        st.markdown("---")
        st.markdown(T("## ⚠️ Risk Assessment", "## ⚠️ 风险评估", "## ⚠️ تقييم المخاطر"))
        risks = strategy.get("risks", [])
        if risks:
            rcols = st.columns(len(risks))
            for i, risk in enumerate(risks):
                with rcols[i]:
                    prob_color = {"高": "#FF6B6B", "中": "#FFD93D", "低": "#4ECDC4",
                                  "High": "#FF6B6B", "Medium": "#FFD93D", "Low": "#4ECDC4"}
                    pc = prob_color.get(risk.get("probability", "中"), "#8899AA")
                    st.markdown(f"""
                    <div style="padding:12px; border-radius:8px; border:1px solid #E8ECF0;">
                        <div style="font-weight:600; color:#1A2332;">{risk['risk']}</div>
                        <div style="margin:6px 0;"><span style="background:{pc}; color:#fff; padding:2px 8px; border-radius:4px; font-size:0.75rem;">{risk.get('probability', '')}</span></div>
                        <div style="font-size:0.8rem; color:#6B7A8F;">🛡 {risk.get('mitigation', '')}</div>
                    </div>
                    """, unsafe_allow_html=True)

    else:
        # Preview of what the strategy will cover
        st.markdown("---")
        pc1, pc2, pc3 = st.columns(3)
        with pc1:
            st.markdown(T(
                f"**Price Optimization**\n\nAnalyze current pricing vs {len(selected_competitors)} competitors. Recommend optimal price points for each SKU based on rating, reviews, and BSR data.",
                f"**价格优化**\n\n基于 {len(selected_competitors)} 个竞品的评分、评论和BSR数据，为每个SKU推荐最优定价策略。",
                f"**تحسين الأسعار**\n\nتحليل التسعير الحالي مقابل {len(selected_competitors)} منافس. التوصية بنقاط سعر مثالية."
            ))
        with pc2:
            st.markdown(T(
                "**Listing Optimization**\n\nImprove A+ Content, add Arabic keywords, optimize bullets based on top competitor patterns.",
                "**Listing 优化**\n\n改进A+内容、添加阿拉伯语关键词、基于竞品模式优化卖点。",
                "**تحسين القوائم**\n\nتحسين محتوى A+ وإضافة كلمات عربية وتحسين النقاط الرئيسية."
            ))
        with pc3:
            st.markdown(T(
                "**Promotional Calendar**\n\nPlan Ramadan, White Friday, and seasonal campaigns with data-backed discount recommendations.",
                "**促销日历**\n\n规划斋月、白五和季节性促销，提供数据支持的折扣建议。",
                "**التقويم الترويجي**\n\nالتخطيط لرمضان والجمعة البيضاء والحملات الموسمية."
            ))
        st.info(T(
            "👆 Click **Generate Strategy** above to get a full AI-powered competitive strategy with actionable steps, expected impact, and KPIs.",
            "👆 点击上方的 **生成策略方案** 获取完整的 AI 竞品策略，包含可执行步骤、预期效果和衡量指标。",
            "👆 انقر **توليد الاستراتيجية** أعلاه للحصول على استراتيجية تنافسية كاملة."
        ))

# ═════════════════════════════════════
#  TAB 4: ENTERPRISE DEEP ANALYSIS
# ═════════════════════════════════════
with tab4:
    if len(selected_competitors) < 2:
        st.info(L["company_waiting"][lang])
        st.stop()

    if not selected_brands:
        st.info(T(
            "No brand data available for the selected products.",
            "所选产品无品牌数据。",
            "لا توجد بيانات علامة تجارية للمنتجات المحددة."
        ))
        st.stop()

    # Section selector
    company_sections = [
        L["company_sec1"][lang], L["company_sec2"][lang],
        L["company_sec3"][lang], L["company_sec4"][lang],
        L["company_sec5"][lang], L["company_sec6"][lang],
    ]
    sel_sec = st.radio(
        T("Jump to section", "跳转至", "انتقال إلى"),
        company_sections, horizontal=True, label_visibility="collapsed"
    )

    st.markdown("---")

    # Section 1: Company Information
    if sel_sec == company_sections[0]:
        render_company_info(selected_brands, brand_product_map, lang)

    # Section 2: Product Layout & Planning
    elif sel_sec == company_sections[1]:
        render_product_layout(selected_brands, brand_product_map,
                              info_f, latest_f, detected_category, lang)

    # Section 3: Technology Analysis
    elif sel_sec == company_sections[2]:
        render_technology(selected_brands, lang)

    # Section 4: Marketing 4P
    elif sel_sec == company_sections[3]:
        render_marketing_4p(selected_brands, brand_product_map,
                            info_f, latest_f, comp_f, detected_category, lang)

    # Section 5: User Analysis
    elif sel_sec == company_sections[4]:
        render_user_analysis(selected_brands, brand_product_map,
                             info_f, sentiment_f, lang)

    # Section 6: Business Model
    elif sel_sec == company_sections[5]:
        render_business_model(selected_brands, brand_product_map, lang)

st.divider()
st.caption(("GCC Competitive Analysis Platform · 7-Segment Framework · " if lang == "en" else "GCC 竞品分析平台 · 7段式框架 · " if lang == "zh" else "منصة تحليل المنافسين · إطار 7 أقسام · ") + T("Last updated: ", "最后更新: ", "آخر تحديث: ") + datetime.now().strftime('%Y-%m-%d'))
