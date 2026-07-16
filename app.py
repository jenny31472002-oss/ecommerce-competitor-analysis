import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import requests
import streamlit as st
from datetime import datetime
from sklearn.preprocessing import MinMaxScaler
import json
import os
import numpy as np

# ─── Safe secret getter for Render (no secrets.toml) ───
def _get_secret(key: str, default: str = "") -> str:
    val = os.environ.get(key)
    if val:
        return val
    try:
        return st.secrets.get(key, default)
    except Exception:
        return default

GROQ_API_KEY = _get_secret("GROQ_API_KEY")
SLACK_WEBHOOK_API_KEY = _get_secret("SLACK_WEBHOOK_API_KEY", "")

# ─── Language labels ───
L = {
    "title": {"en": "GCC E-commerce Competitor Analysis Platform", "ar": "منصة تحليل المنافسين — سوق الخليج"},
    "company": {"en": "Company / Brand", "ar": "الشركة / العلامة التجارية"},
    "market": {"en": "Target Market", "ar": "السوق المستهدف"},
    "products": {"en": "Select Products (2-6)", "ar": "اختر المنتجات (2-6)"},
    "dimensions": {"en": "Analysis Dimensions", "ar": "أبعاد التحليل"},
    "analyze_btn": {"en": "▶ Start Analysis", "ar": "▶ بدء التحليل"},
    "export_pdf": {"en": "📄 Export PDF", "ar": "📄 تصدير PDF"},
    "export_excel": {"en": "📊 Export Excel", "ar": "📊 تصدير إكسل"},
    "tab_overview": {"en": "Comprehensive Comparison", "ar": "مقارنة شاملة"},
    "tab_custom": {"en": "Custom Time Comparison", "ar": "مقارنة مخصصة زمنياً"},
    "tab_strategy": {"en": "AI Strategy", "ar": "استراتيجيات الذكاء الاصطناعي"},
    "avg_price": {"en": "Avg Price", "ar": "متوسط السعر"},
    "min_price": {"en": "Lowest Price", "ar": "أقل سعر"},
    "max_price": {"en": "Highest Price", "ar": "أعلى سعر"},
    "avg_rating": {"en": "Avg Rating", "ar": "متوسط التقييم"},
    "avg_discount": {"en": "Avg Discount", "ar": "متوسط الخصم"},
    "price_trend": {"en": "Price Trend Over Time (AED)", "ar": "اتجاه السعر مع الوقت (درهم)"},
    "radar_chart": {"en": "Multi-Dimension Comparison (Radar)", "ar": "مقارنة متعددة الأبعاد (رادار)"},
    "comparison_table": {"en": "Multi-Dimension Comparison Table", "ar": "جدول مقارنة متعدد الأبعاد"},
    "positioning": {"en": "Price-Rating Positioning Map", "ar": "خريطة تحديد المواقع (السعر-التقييم)"},
    "sentiment": {"en": "Sentiment Distribution", "ar": "توزيع المشاعر"},
    "strategy": {"en": "AI Strategy Recommendations", "ar": "توصيات استراتيجية بالذكاء الاصطناعي"},
    "loading": {"en": "Analyzing data...", "ar": "جاري تحليل البيانات..."},
    "no_data": {"en": "No data available for selected filters.", "ar": "لا توجد بيانات متاحة للفلاتر المحددة."},
    "date": {"en": "Date", "ar": "التاريخ"},
    "price": {"en": "Price (AED)", "ar": "السعر (درهم)"},
    "discount": {"en": "Discount (%)", "ar": "الخصم (%)"},
    "select_time": {"en": "Select Time Range", "ar": "اختر النطاق الزمني"},
    "price_latest": {"en": "Latest Price", "ar": "آخر سعر"},
    "currency": "AED",
    "data_source": {"en": "Data sourced from Amazon.ae", "ar": "البيانات من أمازون الإمارات"},
}

# ─── Dimension definition ───
DIMENSIONS = {
    "price": {"en": "💵 Price (AED)", "ar": "💵 السعر"},
    "discount": {"en": "🏷️ Discount %", "ar": "🏷️ الخصم"},
    "rating": {"en": "⭐ Rating", "ar": "⭐ التقييم"},
    "review_count": {"en": "💬 Review Count", "ar": "💬 عدد المراجعات"},
    "battery": {"en": "🔋 Battery (hrs)", "ar": "🔋 البطارية (ساعة)"},
    "anc": {"en": "🎧 ANC Type", "ar": "🎧 نوع عزل الضوضاء"},
    "water_resistance": {"en": "💧 Water Resistance", "ar": "💧 مقاومة الماء"},
    "weight": {"en": "⚖️ Weight (g)", "ar": "⚖️ الوزن (غم)"},
    "connection": {"en": "📡 Connection", "ar": "📡 الاتصال"},
    "target_user": {"en": "👤 Target User", "ar": "👤 المستخدم المستهدف"},
    "release_date": {"en": "📅 Release Date", "ar": "📅 تاريخ الإصدار"},
}


def load_competitor_data():
    return pd.read_csv("competitor_data.csv", parse_dates=["date"])


def load_product_info():
    return pd.read_csv("product_info.csv")


def load_reviews():
    return pd.read_csv("reviews.csv")


def get_latest_prices(comp_df):
    """Get latest price for each product."""
    latest = comp_df.sort_values("date").groupby("product_name").last().reset_index()
    return latest[["product_name", "price", "discount", "date"]]


def build_comparison_table(comp_df, info_df, products, date_range=None):
    """Build multi-dimension comparison table (rows=dimensions, cols=products)."""
    latest = get_latest_prices(comp_df)
    latest = latest[latest["product_name"].isin(products)]
    info = info_df[info_df["product_name"].isin(products)]

    # Build row by row: one row per dimension
    dim_order = ["price", "discount", "rating", "review_count", "battery", "anc",
                  "water_resistance", "weight", "connection", "target_user", "release_date"]

    rows = []
    for dim in dim_order:
        row = {"Dimension": DIMENSIONS[dim][lang]}
        for p in products:
            pinfo = info[info["product_name"] == p]
            if pinfo.empty:
                row[p] = "—"
                continue

            if dim == "price":
                pr = latest[latest["product_name"] == p]["price"]
                row[p] = f"AED {int(pr.values[0])}" if not pr.empty else "—"
            elif dim == "discount":
                disc = latest[latest["product_name"] == p]["discount"]
                row[p] = f"{disc.values[0]}%" if not disc.empty else "—"
            elif dim == "rating":
                val = pinfo["rating"].values[0]
                row[p] = f"{'⭐' * int(val)} {val}"
            elif dim == "review_count":
                row[p] = f"{pinfo['review_count'].values[0]:,}"
            elif dim == "battery":
                row[p] = f"{pinfo['battery_hours'].values[0]}h"
            else:
                row[p] = str(pinfo[dim].values[0]) if dim in pinfo.columns else "—"
        rows.append(row)

    return pd.DataFrame(rows)


def plot_price_trend(comp_df, products, date_range=None):
    """Plot multi-product price trend."""
    mask = comp_df["product_name"].isin(products)
    if date_range:
        mask &= (comp_df["date"] >= pd.Timestamp(date_range[0]))
        mask &= (comp_df["date"] <= pd.Timestamp(date_range[1]))
    df = comp_df[mask].copy()

    if df.empty:
        return None

    fig = px.line(
        df, x="date", y="price", color="product_name",
        title=L["price_trend"][lang],
        labels={"date": L["date"][lang], "price": f"{L['price'][lang]}", "product_name": ""},
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_layout(
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def plot_radar(info_df, products):
    """Multi-dimension radar chart."""
    df = info_df[info_df["product_name"].isin(products)].copy()
    if df.empty:
        return None

    # Normalize numeric columns
    radar_dims = ["rating", "review_count", "battery_hours", "base_price_aed"]
    labels_map = {
        "rating": L["avg_rating"][lang],
        "review_count": "Review Count" if lang == "en" else "عدد المراجعات",
        "battery_hours": DIMENSIONS["battery"][lang].replace("🔋 ", ""),
        "base_price_aed": L["avg_price"][lang],
    }

    scaler = MinMaxScaler()
    numeric = df[radar_dims].values.astype(float)
    scaled = scaler.fit_transform(numeric)

    fig = go.Figure()
    for i, row in df.iterrows():
        fig.add_trace(go.Scatterpolar(
            r=scaled[df.index.get_loc(i)].tolist() + [scaled[df.index.get_loc(i)][0]],
            theta=list(labels_map.values()) + [list(labels_map.values())[0]],
            fill="toself",
            name=row["product_name"],
        ))

    fig.update_layout(
        polar=dict(radialaxis=dict(visible=True, range=[0, 1])),
        title=L["radar_chart"][lang],
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def plot_positioning_map(info_df, comp_df, products):
    """Price-Rating positioning bubble chart."""
    latest = get_latest_prices(comp_df)
    df = info_df[info_df["product_name"].isin(products)].merge(
        latest[["product_name", "price"]], on="product_name", how="left"
    )

    fig = px.scatter(
        df, x="price", y="rating", size="review_count", text="product_name",
        title=L["positioning"][lang],
        labels={"price": f"{L['price'][lang]}", "rating": L["avg_rating"][lang]},
        size_max=60,
        color="product_name",
        color_discrete_sequence=px.colors.qualitative.Bold,
    )
    fig.update_traces(textposition="top center")
    fig.update_layout(
        xaxis_title=f"{L['price'][lang]}",
        yaxis_title=L["avg_rating"][lang],
        showlegend=False,
    )
    return fig


def plot_sentiment(reviews_series):
    """Simple keyword-based sentiment distribution."""
    positive_kw = [
        "great", "excellent", "best", "amazing", "love", "fantastic", "perfect",
        "recommend", "impressive", "رائع", "ممتاز", "أنصح", "جيد", "أصلي",
    ]
    negative_kw = [
        "bad", "poor", "worse", "worst", "expensive", "issue", "problem", "disappointed",
        "drains", "connectivity", "سيء", "ضعيف", "مشكلة", "مرتفع", "غالي",
    ]

    results = {"POSITIVE": 0, "NEGATIVE": 0, "NEUTRAL": 0}
    for review in reviews_series:
        text = str(review).lower()
        pos = sum(1 for kw in positive_kw if kw in text)
        neg = sum(1 for kw in negative_kw if kw in text)
        if pos > neg:
            results["POSITIVE"] += 1
        elif neg > pos:
            results["NEGATIVE"] += 1
        else:
            results["NEUTRAL"] += 1

    df = pd.DataFrame([{"sentiment": k, "count": v} for k, v in results.items()])
    fig = px.bar(
        df, x="sentiment", y="count", color="sentiment",
        title=L["sentiment"][lang],
        labels={"sentiment": "Sentiment", "count": "Count"},
        color_discrete_map={
            "POSITIVE": "#2ecc71", "NEGATIVE": "#e74c3c", "NEUTRAL": "#95a5a6"
        },
    )
    return fig


def _build_swot(info_df, products, lang="en"):
    """Build SWOT analysis content based on product data."""
    df = info_df[info_df["product_name"].isin(products)]

    # Identify highest-rated and most popular product
    best_rated = df.loc[df["rating"].idxmax(), "product_name"] if not df.empty else ""
    most_reviews = df.loc[df["review_count"].idxmax(), "product_name"] if not df.empty else ""
    cheapest = df.loc[df["base_price_aed"].idxmin(), "product_name"] if not df.empty else ""

    strengths = [
        f"{best_rated}: Highest rated ({df['rating'].max()}/5)" if best_rated else "",
        f"{cheapest}: Best price positioning (AED {df['base_price_aed'].min()})" if cheapest else "",
        "Strong ANC features on premium models",
    ]
    weaknesses = [
        f"Price gap between premium ({df['base_price_aed'].max():.0f} AED) and budget ({df['base_price_aed'].min():.0f} AED) products",
        "Limited water resistance on some models",
    ]
    opportunities = [
        "Ramadan & Eid promotional window approaching",
        "Dubai Shopping Festival — bundle deals opportunity",
    ]
    threats = [
        "New entrants (JBL, Bose) increasing competition on Amazon.ae",
        "Price war risk during White Friday",
    ]

    labels = {
        "s_title": "Strengths" if lang == "en" else "نقاط القوة",
        "w_title": "Weaknesses" if lang == "en" else "نقاط الضعف",
        "o_title": "Opportunities" if lang == "en" else "الفرص",
        "t_title": "Threats" if lang == "en" else "التهديدات",
    }

    return {
        **labels,
        "strengths": [s for s in strengths if s],
        "weaknesses": [w for w in weaknesses if w],
        "opportunities": opportunities,
        "threats": threats,
    }


def generate_strategy(product_name, competitor_data, sentiment, lang):
    """Generate strategy using Groq LLM (unchanged from original)."""
    date = datetime.now()

    product_text = competitor_data.to_string() if hasattr(competitor_data, 'to_string') else str(competitor_data)
    prompt_lang = "English" if lang == "en" else "Arabic"

    prompt = f"""
    You are a business strategist specializing in e-commerce in the GCC / Middle East market.
    Provide recommendations in {prompt_lang}.

    Based on the following details, suggest actionable strategies to optimize pricing, promotions,
    and customer satisfaction for the selected product.

    1. **Product Name**: {product_name}

    2. **Competitor Data**:
    {product_text}

    3. **Sentiment Analysis**: {sentiment}

    4. **Today's Date**: {str(date)}

    Market Context (GCC / Middle East):
    - Main platforms: Amazon.ae, Noon.com, Sharaf DG
    - Peak seasons: Ramadan, Eid Al-Fitr, Eid Al-Adha, UAE National Day (Dec 2),
      Saudi Founding Day (Feb 22), White Friday (Nov), Dubai Shopping Festival (Dec-Jan)
    - Consumers value premium brands, fast delivery, Arabic customer support
    - Bilingual (English + Arabic) marketing is essential

    Provide structured recommendations in {prompt_lang}:
    1. **Pricing Strategy**
    2. **Promotional Campaign Ideas**
    3. **Customer Satisfaction Recommendations**
    """

    try:
        res = requests.post(
            "https://api.groq.com/openai/v1/chat/completions",
            json={
                "messages": [{"role": "user", "content": prompt}],
                "model": "llama-3.1-8b-instant",
                "temperature": 0,
            },
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {GROQ_API_KEY}",
            },
            timeout=30,
        )
        res_data = res.json()
        if "choices" not in res_data or not res_data["choices"]:
            return f"⚠️ API error: {res_data.get('error', {}).get('message', 'Unknown error')}"
        return res_data["choices"][0]["message"]["content"]
    except Exception as e:
        return f"⚠️ Failed to generate: {str(e)}"


def send_to_slack(data):
    """Send to Slack."""
    try:
        payload = {"text": data[:4000]}
        requests.post(
            SLACK_WEBHOOK_API_KEY,
            data=json.dumps(payload),
            headers={"Content-Type": "application/json"},
        )
    except Exception:
        pass


# ════════════════════════════════════════════
#  Streamlit App
# ════════════════════════════════════════════

st.set_page_config(
    page_title="GCC E-commerce Competitor Analysis",
    page_icon="🌍",
    layout="wide",
)

# ─── Language toggle ───
if "lang" not in st.session_state:
    st.session_state.lang = "en"
lang = st.session_state.lang

# ─── Load data ───
@st.cache_data(ttl=300)
def load_data():
    return load_competitor_data(), load_product_info(), load_reviews()

comp_df, info_df, reviews_df = load_data()

# ─── Header ───
col_title_l, col_title_r = st.columns([3, 1])
with col_title_l:
    st.title(L["title"][lang])
with col_title_r:
    c1, c2 = st.columns(2)
    with c1:
        if st.button("🇬🇧 EN", use_container_width=True):
            st.session_state.lang = "en"
            st.rerun()
    with c2:
        if st.button("🇸🇦 AR", use_container_width=True):
            st.session_state.lang = "ar"
            st.rerun()

st.caption(L["data_source"][lang])

# ════════════════════════════════════════════
#  LEFT PANEL (Sidebar)
# ════════════════════════════════════════════

with st.sidebar:
    st.header("⚙️ " + (L["company"][lang] if lang == "en" else "⚙️ الإعدادات"))

    all_products = sorted(comp_df["product_name"].unique().tolist())
    selected_products = st.multiselect(
        L["products"][lang],
        all_products,
        default=all_products,
    )

    if len(selected_products) < 2:
        st.warning("Please select at least 2 products." if lang == "en" else "يرجى اختيار منتجين على الأقل")

    st.divider()

    # Dimension selection
    st.subheader(L["dimensions"][lang])
    default_dims = ["price", "discount", "rating", "review_count", "battery", "anc"]
    selected_dims = []
    for key in DIMENSIONS:
        checked = st.checkbox(DIMENSIONS[key][lang], value=(key in default_dims))
        if checked:
            selected_dims.append(key)

    st.divider()

    # Market selection
    markets = ["UAE", "KSA", "Qatar", "Kuwait", "Oman", "Bahrain", "GCC All"]
    selected_market = st.selectbox(L["market"][lang], markets, index=0)

    st.divider()

    # Analyze button
    analyze_clicked = st.button(L["analyze_btn"][lang], type="primary", use_container_width=True)

    st.divider()
    st.caption(f"🛒 {L['data_source'][lang]}")

# ════════════════════════════════════════════
#  RIGHT PANEL (Content)
# ════════════════════════════════════════════

tab1, tab2, tab3 = st.tabs([
    L["tab_overview"][lang],
    L["tab_custom"][lang],
    L["tab_strategy"][lang],
])

# ──── TAB 1: Comprehensive Comparison ────

with tab1:
    if len(selected_products) < 2:
        st.info(L["no_data"][lang])
    else:
        # Section 1: Overview Metric Cards
        col_cards = st.columns(5)
        latest = get_latest_prices(comp_df)
        latest_filtered = latest[latest["product_name"].isin(selected_products)]
        info_filtered = info_df[info_df["product_name"].isin(selected_products)]

        avg_price_val = int(latest_filtered["price"].mean())
        min_price_val = int(latest_filtered["price"].min())
        max_price_val = int(latest_filtered["price"].max())
        avg_rating_val = round(info_filtered["rating"].mean(), 1)
        avg_disc_val = round(latest_filtered["discount"].mean(), 1)

        metrics = [
            (L["avg_price"][lang], f"AED {avg_price_val}", f"Min: AED {min_price_val}"),
            (L["min_price"][lang], f"AED {min_price_val}", f"From {latest_filtered.loc[latest_filtered['price'].idxmin(), 'product_name']}"),
            (L["max_price"][lang], f"AED {max_price_val}", f"From {latest_filtered.loc[latest_filtered['price'].idxmax(), 'product_name']}"),
            (L["avg_rating"][lang], f"{avg_rating_val} / 5", f"{len(info_filtered)} products"),
            (L["avg_discount"][lang], f"{avg_disc_val}%", "Current avg discount"),
        ]

        for i, (label, value, help_text) in enumerate(metrics):
            with col_cards[i]:
                st.metric(label=label, value=value, help=help_text)

        st.divider()

        # Section 2: Comparison Table
        st.subheader(L["comparison_table"][lang])
        table_df = build_comparison_table(comp_df, info_df, selected_products)

        # Filter rows by selected dimensions only
        available_rows = [DIMENSIONS[d][lang] for d in DIMENSIONS if d in selected_dims]
        table_df_display = table_df[table_df["Dimension"].isin(available_rows)]
        st.dataframe(table_df_display, use_container_width=True, hide_index=True)

        st.divider()

        # Section 3: Charts (2-column grid)
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            price_fig = plot_price_trend(comp_df, selected_products)
            if price_fig:
                st.plotly_chart(price_fig, key="price_trend_tab1", use_container_width=True)

        with col_chart2:
            radar_fig = plot_radar(info_df, selected_products)
            if radar_fig:
                st.plotly_chart(radar_fig, key="radar_tab1", use_container_width=True)

        st.divider()

        # Section 4: Positioning Map + Sentiment (2-column)
        col_pos, col_sent = st.columns(2)

        with col_pos:
            pos_fig = plot_positioning_map(info_df, comp_df, selected_products)
            if pos_fig:
                st.plotly_chart(pos_fig, key="positioning_tab1", use_container_width=True)

        with col_sent:
            product_reviews = reviews_df[reviews_df["product_name"].isin(selected_products)]
            if not product_reviews.empty:
                sent_fig = plot_sentiment(product_reviews["reviews"])
                st.plotly_chart(sent_fig, key="sentiment_tab1", use_container_width=True)

        st.divider()

        # Section 5: SWOT Matrix
        st.subheader("SWOT Analysis" if lang == "en" else "تحليل SWOT")
        swot_data = _build_swot(info_df, selected_products, lang)

        swot_cols = st.columns(2)
        with swot_cols[0]:
            st.markdown(f"**🟢 {swot_data['s_title']}**")
            for item in swot_data["strengths"]:
                st.markdown(f"- {item}")
            st.markdown(f"**🔴 {swot_data['w_title']}**")
            for item in swot_data["weaknesses"]:
                st.markdown(f"- {item}")
        with swot_cols[1]:
            st.markdown(f"**🔵 {swot_data['o_title']}**")
            for item in swot_data["opportunities"]:
                st.markdown(f"- {item}")
            st.markdown(f"**⚫ {swot_data['t_title']}**")
            for item in swot_data["threats"]:
                st.markdown(f"- {item}")

# ──── TAB 2: Custom Time Comparison ────

with tab2:
    if len(selected_products) < 2:
        st.info(L["no_data"][lang])
    else:
        min_date = comp_df["date"].min().date()
        max_date = comp_df["date"].max().date()

        date_range = st.date_input(
            L["select_time"][lang],
            value=(min_date, max_date),
            min_value=min_date,
            max_value=max_date,
        )

        if isinstance(date_range, tuple) and len(date_range) == 2:
            start_dt, end_dt = date_range[0], date_range[1]
            dr = (start_dt, end_dt)

            # Filtered price trend
            price_fig2 = plot_price_trend(comp_df, selected_products, date_range=dr)
            if price_fig2:
                st.plotly_chart(price_fig2, key="price_trend_tab2", use_container_width=True)

            # Custom comparison table with delta
            mask = (comp_df["product_name"].isin(selected_products)) & \
                   (comp_df["date"] >= pd.Timestamp(start_dt)) & \
                   (comp_df["date"] <= pd.Timestamp(end_dt))
            period_data = comp_df[mask]

            if not period_data.empty:
                period_stats = period_data.groupby("product_name").agg(
                    start_price=("price", "first"),
                    end_price=("price", "last"),
                    min_price=("price", "min"),
                    max_price=("price", "max"),
                    avg_discount=("discount", "mean"),
                ).reset_index()

                st.subheader(f"📊 {L['comparison_table'][lang]} ({start_dt} → {end_dt})")
                period_stats["price_change"] = period_stats["end_price"] - period_stats["start_price"]
                period_stats["change_pct"] = round(
                    (period_stats["end_price"] - period_stats["start_price"]) / period_stats["start_price"] * 100, 1
                )

                display = period_stats.rename(columns={
                    "product_name": "Product" if lang == "en" else "المنتج",
                    "start_price": "Start Price" if lang == "en" else "سعر البداية",
                    "end_price": "End Price" if lang == "en" else "سعر النهاية",
                    "min_price": "Min" if lang == "en" else "الأدنى",
                    "max_price": "Max" if lang == "en" else "الأقصى",
                    "price_change": "Change (AED)" if lang == "en" else "التغير",
                    "change_pct": "Change %" if lang == "en" else "نسبة التغير",
                    "avg_discount": "Avg Discount %" if lang == "en" else "متوسط الخصم",
                })
                st.dataframe(display, use_container_width=True, hide_index=True)

# ──── TAB 3: AI Strategy ────

with tab3:
    if len(selected_products) < 2:
        st.info(L["no_data"][lang])
    else:
        with st.spinner("🧠 " + L["loading"][lang]):
            latest_data = comp_df[comp_df["product_name"].isin(selected_products)][
                ["product_name", "price", "discount", "date"]
            ].tail(20)

            product_reviews_tab3 = reviews_df[reviews_df["product_name"].isin(selected_products)]
            sentiments_tab3 = ""
            if not product_reviews_tab3.empty:
                pos = sum(1 for r in product_reviews_tab3["reviews"] if any(kw in str(r).lower()
                    for kw in ["great", "excellent", "best", "amazing", "love", "رائع", "ممتاز"]))
                neg = sum(1 for r in product_reviews_tab3["reviews"] if any(kw in str(r).lower()
                    for kw in ["bad", "poor", "worst", "expensive", "issue", "problem", "سيء", "ضعيف"]))
                sentiments_tab3 = f"Positive: {pos}, Negative: {neg}, Total: {len(product_reviews_tab3)}"

            rec = generate_strategy(
                ", ".join(selected_products),
                latest_data,
                sentiments_tab3,
                lang,
            )

            st.subheader(L["strategy"][lang])
            st.markdown(rec)

            send_to_slack(rec)

        # Export buttons
        st.divider()
        col_exp1, col_exp2 = st.columns(2)
        with col_exp1:
            st.button(L["export_pdf"][lang], use_container_width=True, disabled=True,
                       help="Coming soon" if lang == "en" else "قريباً")
        with col_exp2:
            st.button(L["export_excel"][lang], use_container_width=True, disabled=True,
                       help="Coming soon" if lang == "en" else "قريباً")

# ─── Footer ───
st.divider()
st.caption(
    f"🌍 GCC E-commerce Competitor Dashboard · Data from Amazon.ae & Noon.com · "
    f"Powered by Groq LLaMA-3 & Streamlit · Last updated: {datetime.now().strftime('%Y-%m-%d')}"
)
