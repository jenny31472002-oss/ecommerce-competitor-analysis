"""
Company-level analysis functions for 6 deep-dive sections.
Trilingual support via T() function. 3-tier: hardcoded → data-driven → AI/fallback.
"""
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from datetime import datetime

from company_profiles import COMPANY_PROFILES, PARENT_COMPANY, get_company_profile, get_parent_brand

# ─── Brand list for extraction ───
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


def _brand_products(brand: str, info_f: pd.DataFrame) -> pd.DataFrame:
    """Filter products belonging to a brand (or its parent)."""
    parent = get_parent_brand(brand)
    rows = []
    for _, row in info_f.iterrows():
        raw_brand = _extract_brand(row["product_name"])
        if raw_brand and get_parent_brand(raw_brand) == parent:
            rows.append(row)
    return pd.DataFrame(rows) if rows else pd.DataFrame()


def _brand_kpis(brand: str, info_f: pd.DataFrame, latest_f: pd.DataFrame) -> dict:
    """Aggregate product KPIs to brand level."""
    bp = _brand_products(brand, info_f)
    bl = _brand_products(brand, latest_f)
    return {
        "product_count": len(bp),
        "avg_rating": round(bp["rating"].mean(), 1) if not bp.empty else 0,
        "total_reviews": int(bp["review_count"].sum()),
        "avg_price": int(bl["price"].mean()) if not bl.empty else 0,
        "price_min": int(bl["price"].min()) if not bl.empty else 0,
        "price_max": int(bl["price"].max()) if not bl.empty else 0,
        "avg_lq": round(bp["listing_quality_score"].mean(), 1) if "listing_quality_score" in bp.columns and not bp.empty else 0,
    }


def _format_brand(brand: str) -> str:
    """Return a cleaned brand name for display."""
    known = {
        "Anker Group": "Anker", "JBL": "JBL (Harman)", "Ring": "Ring (Amazon)",
        "iRobot": "iRobot (Amazon)", "EZVIZ": "EZVIZ (海康)", "JMGO": "坚果JMGO",
    }
    return known.get(brand, brand)


def _display_key_insight(lang, en_text, zh_text, ar_text=""):
    """Shorthand to display a trilingual insight."""
    if lang == "en":
        return en_text
    elif lang == "zh":
        return zh_text
    return ar_text if ar_text else en_text


# ══════════════════════════════════════════════════
#  SECTION 1: COMPANY INFO
# ══════════════════════════════════════════════════
def render_company_info(selected_brands: list, brand_product_map: dict, lang: str):
    """Display company vision, history, team, funding, tech background."""
    st.subheader(_display_key_insight(lang,
        "Company Information", "公司信息", "معلومات الشركة"))

    found_any = False
    for brand in selected_brands:
        profile = get_company_profile(brand)
        if not profile:
            continue
        found_any = True
        display_name = _format_brand(brand)

        with st.expander(f"**{display_name}** — {profile.get('full_name', '')}", expanded=True):
            # ── Vision & Mission ──
            vc1, vc2 = st.columns(2)
            with vc1:
                st.markdown(f"**{_display_key_insight(lang, 'Vision', '愿景')}**")
                st.markdown(f"{profile.get('vision', '—')}")
            with vc2:
                st.markdown(f"**{_display_key_insight(lang, 'Mission', '使命')}**")
                st.markdown(f"{profile.get('mission', '—')}")

            # ── Key Metrics Row ──
            st.markdown("---")
            mc = st.columns(5)
            mc[0].metric(_display_key_insight(lang, "Founded", "成立"), profile.get("founded", "—"))
            mc[1].metric(_display_key_insight(lang, "Employees", "员工"), profile.get("employees", "—"))
            mc[2].metric(_display_key_insight(lang, "Revenue", "营收"), str(profile.get("annual_revenue", "—")))
            mc[3].metric(_display_key_insight(lang, "Patents", "专利"), profile.get("patents_global", "—"))
            mc[4].metric(_display_key_insight(lang, "HQ", "总部"), profile.get("headquarters", "—")[:12])

            # ── Development History ──
            st.markdown("---")
            st.markdown(f"**{_display_key_insight(lang, 'Development History', '发展历程')}**")
            milestones = profile.get("milestones", [])
            for year, event in milestones:
                st.markdown(f"- **{year}**: {event}")

            # ── Funding & Resources ──
            if "funding" in profile:
                st.markdown("---")
                st.markdown(f"**{_display_key_insight(lang, 'Funding & Resources', '融资与资源')}**")
                st.markdown(f"**{_display_key_insight(lang, 'Funding', '融资')}**: {profile['funding']}")
                if "investors" in profile:
                    st.markdown(f"**{_display_key_insight(lang, 'Investors', '投资者')}**: {profile['investors']}")
                st.markdown(f"**{_display_key_insight(lang, 'R&D Centers', '研发中心')}**: {', '.join(profile.get('rd_centers', []))}")
                st.markdown(f"**{_display_key_insight(lang, 'Manufacturing', '制造基地')}**: {profile.get('manufacturing', '—')}")

            # ── Tech Background ──
            if "tech_stack" in profile:
                st.markdown("---")
                st.markdown(f"**{_display_key_insight(lang, 'Technology Background', '技术背景')}**")
                st.markdown(f"**{_display_key_insight(lang, 'Tech Stack', '技术栈')}**: {', '.join(profile['tech_stack'])}")
                st.markdown(f"**{_display_key_insight(lang, 'Patent Focus', '专利方向')}**: {', '.join(profile.get('patent_focus', []))}")
                st.markdown(f"**{_display_key_insight(lang, 'Technical Barriers', '技术壁垒')}**: {profile.get('tech_barriers', '—')}")

    if not found_any:
        st.info(_display_key_insight(lang,
            "No company profile data available for selected products.",
            "暂未收录所选产品的公司档案数据。",
            "لا توجد بيانات ملف الشركة للمنتجات المحددة."))


# ══════════════════════════════════════════════════
#  SECTION 2: PRODUCT LAYOUT & PLANNING
# ══════════════════════════════════════════════════
def render_product_layout(selected_brands: list, brand_product_map: dict,
                          info_f: pd.DataFrame, latest_f: pd.DataFrame,
                          detected_category: str, lang: str):
    """Display strategic positioning (bubble chart), feature comparison, UX insights."""
    st.subheader(_display_key_insight(lang,
        "Product Layout & Planning", "产品布局与规划", "تخطيط المنتج"))

    # Aggregate brand-level KPIs
    brand_data = []
    for brand in selected_brands:
        kpis = _brand_kpis(brand, info_f, latest_f)
        if kpis["product_count"] == 0:
            continue
        brand_data.append({
            "brand": _format_brand(brand),
            "avg_price": kpis["avg_price"],
            "avg_rating": kpis["avg_rating"],
            "product_count": kpis["product_count"],
            "total_reviews": kpis["total_reviews"],
            "avg_lq": kpis["avg_lq"],
        })

    if not brand_data:
        st.info(_display_key_insight(lang,
            "Not enough product data for analysis.", "暂无足够的产品数据分析。"))
        return

    df_brands = pd.DataFrame(brand_data)

    # ── Brand Positioning Bubble Chart ──
    col1, col2 = st.columns(2)
    with col1:
        fig = px.scatter(df_brands, x="avg_price", y="avg_rating",
                         size="total_reviews", text="brand",
                         title=_display_key_insight(lang,
                             "Brand Positioning: Price vs Rating",
                             "品牌定位: 均价 vs 均评分"),
                         size_max=60, labels={"avg_price": "Avg Price (AED)", "avg_rating": "Avg Rating"})
        fig.update_traces(textposition="top center", textfont=dict(color="#1A2332"))
        fig.update_layout(paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", height=350)
        st.plotly_chart(fig, key="company_pos_bubble", use_container_width=True)

        # Insight text
        best_rating_brand = df_brands.loc[df_brands["avg_rating"].idxmax(), "brand"]
        cheapest_brand = df_brands.loc[df_brands["avg_price"].idxmin(), "brand"]
        st.info(_display_key_insight(lang,
            f"**Positioning:** {best_rating_brand} leads in rating ({df_brands['avg_rating'].max()}). "
            f"{cheapest_brand} has the lowest avg price (AED {df_brands['avg_price'].min()}).",
            f"**定位分析:** {best_rating_brand} 评分领先 ({df_brands['avg_rating'].max()})。"
            f"{cheapest_brand} 均价最低 (AED {df_brands['avg_price'].min()})。"))

    with col2:
        # Product count + listing quality bar
        fig = px.bar(df_brands.sort_values("product_count"),
                     x="brand", y="product_count", text_auto=True,
                     title=_display_key_insight(lang,
                         "Product Count per Brand", "各品牌产品数量"),
                     color="avg_lq", color_continuous_scale="tealgrn",
                     labels={"product_count": "Products", "avg_lq": "LQ Score"})
        fig.update_layout(showlegend=False, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", height=350)
        st.plotly_chart(fig, key="company_prod_count", use_container_width=True)

        st.info(_display_key_insight(lang,
            f"**Portfolio:** {df_brands.loc[df_brands['product_count'].idxmax(), 'brand']} "
            f"has the most products ({int(df_brands['product_count'].max())}) in this category.",
            f"**产品线:** {df_brands.loc[df_brands['product_count'].idxmax(), 'brand']} "
            f"在该品类产品最多 ({int(df_brands['product_count'].max())}个)。"))

    # ── Feature Comparison Table ──
    st.markdown("---")
    st.markdown(f"**{_display_key_insight(lang, 'Brand Feature Comparison', '品牌规格对比')}**")
    numeric_cols = info_f.select_dtypes(include=["int64", "float64"]).columns.tolist()
    hide_cols = {"base_price_aed", "review_count", "listing_quality_score", "social_mentions", "warranty_months"}
    spec_cols = [c for c in numeric_cols if c not in hide_cols][:6]

    if spec_cols:
        table_data = []
        for brand in selected_brands:
            bp = _brand_products(brand, info_f)
            if bp.empty:
                continue
            row = {"Brand": _format_brand(brand), "Products": len(bp)}
            for col in spec_cols:
                vals = bp[col].dropna()
                row[col] = vals.mean() if not vals.empty else "—"
            table_data.append(row)
        if table_data:
            st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)

    # ── Strategic Insight ──
    st.markdown("---")
    if len(df_brands) >= 2:
        highest_lq = df_brands.loc[df_brands["avg_lq"].idxmax(), "brand"]
        max_lq = df_brands["avg_lq"].max()
        st.success(_display_key_insight(lang,
            f"**Strategic Insight:** {highest_lq} has the highest listing quality ({max_lq}/10), "
            f"indicating strong content strategy and UX focus in this category. "
            f"{'Market is ' + ('concentrated' if len(df_brands) <= 3 else 'fragmented')} "
            f"with {len(df_brands)} brands competing.",
            f"**战略洞察:** {highest_lq} 的Listing质量最高({max_lq}/10)，"
            f"说明在该品类中内容和用户体验策略出色。"
            f"{len(df_brands)}个品牌{'集中度较高' if len(df_brands) <= 3 else '竞争分散'}。"))


# ══════════════════════════════════════════════════
#  SECTION 3: TECHNOLOGY ANALYSIS
# ══════════════════════════════════════════════════
def render_technology(selected_brands: list, lang: str):
    """Display patent comparison, tech barriers, R&D investment."""
    st.subheader(_display_key_insight(lang,
        "Technology Analysis", "技术分析", "تحليل التكنولوجيا"))

    # Collect tech data from profiles
    tech_data = []
    for brand in selected_brands:
        profile = get_company_profile(brand)
        if not profile:
            continue
        tech_data.append({
            "brand": _format_brand(brand),
            "patents": profile.get("patents_global", 0),
            "tech_barriers": profile.get("tech_barriers", "—"),
            "tech_stack": ", ".join(profile.get("tech_stack", [])),
            "patent_focus": ", ".join(profile.get("patent_focus", [])),
            "rd_centers": ", ".join(profile.get("rd_centers", [])),
        })

    if not tech_data:
        st.info(_display_key_insight(lang,
            "No technology data available.", "暂无技术数据。"))
        return

    df_tech = pd.DataFrame(tech_data)

    # ── Patent Count Bar Chart ──
    fig = px.bar(df_tech.sort_values("patents"), x="brand", y="patents",
                 text_auto=True,
                 title=_display_key_insight(lang,
                     "Global Patent Count by Company", "全球专利数量对比"),
                 color="patents", color_continuous_scale="tealgrn",
                 labels={"patents": "Patents", "brand": "Brand"})
    fig.update_layout(showlegend=False, paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", height=350)
    st.plotly_chart(fig, key="company_patents", use_container_width=True)

    # ── Patent Focus Tags ──
    st.markdown("---")
    st.markdown(f"**{_display_key_insight(lang, 'Patent Focus Areas', '专利方向')}**")
    for item in tech_data:
        st.markdown(f"- **{item['brand']}**: {item['patent_focus']}")

    # ── Tech Barriers Cards ──
    st.markdown("---")
    st.markdown(f"**{_display_key_insight(lang, 'Core Technical Barriers', '核心技术壁垒')}**")
    barriers_cols = st.columns(min(3, len(tech_data)))
    for i, item in enumerate(tech_data):
        with barriers_cols[i % 3]:
            st.markdown(f"""
            <div style="padding:12px; border-radius:8px; border:1px solid #E8ECF0; background:#FFFFFF; height:100%;">
                <div style="font-weight:600; color:#1A2332; margin-bottom:6px;">{item['brand']}</div>
                <div style="font-size:0.85rem; color:#6B7A8F;">{item['tech_barriers']}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── R&D Centers ──
    st.markdown("---")
    st.markdown(f"**{_display_key_insight(lang, 'R&D Centers', '研发中心布局')}**")
    for item in tech_data:
        st.markdown(f"- **{item['brand']}**: {item['rd_centers']}")


# ══════════════════════════════════════════════════
#  SECTION 4: MARKETING 4P
# ══════════════════════════════════════════════════
def render_marketing_4p(selected_brands: list, brand_product_map: dict,
                        info_f: pd.DataFrame, latest_f: pd.DataFrame,
                        comp_f: pd.DataFrame, detected_category: str, lang: str):
    """Display 2x2 grid: Product, Price, Place, Promotion."""
    st.subheader(_display_key_insight(lang,
        "Marketing 4P Analysis", "营销 4P 分析", "تحليل التسويق 4P"))

    # Aggregate brand data
    brand_rows = []
    for brand in selected_brands:
        kpis = _brand_kpis(brand, info_f, latest_f)
        profile = get_company_profile(brand)
        bp = _brand_products(brand, info_f)
        bl = _brand_products(brand, latest_f)
        bc = _brand_products(brand, comp_f)

        warranty = int(bp["warranty_months"].mean()) if "warranty_months" in bp.columns and not bp.empty else 12
        usp_list = bp["usp"].tolist() if not bp.empty else []
        ad_levels = bp["ad_spend_estimate"].tolist() if "ad_spend_estimate" in bp.columns and not bp.empty else []
        seller_types = bp["seller_type"].tolist() if not bp.empty else []

        brand_rows.append({
            "brand": _format_brand(brand),
            "product_count": kpis["product_count"],
            "avg_price": kpis["avg_price"],
            "price_min": kpis["price_min"],
            "price_max": kpis["price_max"],
            "avg_rating": kpis["avg_rating"],
            "avg_warranty": warranty,
            "usp": usp_list[0] if usp_list else "—",
            "ad_level": max(set(ad_levels), key=ad_levels.count) if ad_levels else "Medium",
            "seller_type": max(set(seller_types), key=seller_types.count) if seller_types else "—",
            "products": ", ".join(bp["product_name"].tolist()[:3]) if not bp.empty else "",
            "avg_lq": kpis["avg_lq"],
            "profiles": profile,
        })

    if not brand_rows:
        st.info(_display_key_insight(lang, "No data for 4P analysis.", "暂无4P分析数据。"))
        return

    # ── 2x2 Grid ──
    p_cols = st.columns(2)

    # PRODUCT
    with p_cols[0]:
        st.markdown(f"**{_display_key_insight(lang, '📦 Product (产品)', '📦 Product')}**")
        with st.container(border=True):
            for br in brand_rows:
                st.markdown(f"**{br['brand']}** ({br['product_count']} products)")
                st.markdown(f"- {_display_key_insight(lang, 'Rating', '评分')}: {br['avg_rating']}/5")
                st.markdown(f"- {_display_key_insight(lang, 'Warranty', '保修')}: {br['avg_warranty']}mo")
                if br["usp"]:
                    st.markdown(f"- USP: {br['usp']}")
                st.markdown(f"- {_display_key_insight(lang, 'Listing Quality', 'Listing质量')}: {br['avg_lq']}/10")
                st.markdown("")

    # PRICE
    with p_cols[1]:
        st.markdown(f"**{_display_key_insight(lang, '💰 Price (价格)', '💰 Price')}**")
        with st.container(border=True):
            for br in brand_rows:
                st.markdown(f"**{br['brand']}**: "
                            f"AED {br['price_min']:,} ~ AED {br['price_max']:,} "
                            f"({_display_key_insight(lang, 'avg', '均价')} AED {br['avg_price']:,})")
                price_position = "Premium" if br["avg_price"] > 3000 else ("Mid" if br["avg_price"] > 800 else "Budget")
                st.markdown(f"- {_display_key_insight(lang, 'Positioning', '定位')}: {price_position}")
                st.markdown("")

        # Price positioning chart
        p_data = pd.DataFrame(brand_rows)
        fig = px.bar(p_data.sort_values("avg_price"), x="brand", y="avg_price", text_auto=True,
                     title=_display_key_insight(lang, "Avg Price per Brand", "各品牌均价"),
                     color="avg_price", color_continuous_scale="tealgrn")
        fig.update_layout(showlegend=False, paper_bgcolor="#FFFFFF", height=250)
        st.plotly_chart(fig, key="company_4p_price", use_container_width=True)

    # PLACE
    st.markdown("---")
    p_cols2 = st.columns(2)
    with p_cols2[0]:
        st.markdown(f"**{_display_key_insight(lang, '🏬 Place / Channel (渠道)', '🏬 Place')}**")
        with st.container(border=True):
            for br in brand_rows:
                channel_str = br.get("seller_type", "Amazon")
                st.markdown(f"**{br['brand']}**: {channel_str}")
                # Profile-based channel info
                profile = br.get("profiles", {})
                if isinstance(profile, dict):
                    bm = profile.get("business_model", "")
                    if bm:
                        st.markdown(f"- {bm[:80]}...")
                st.markdown("")

    # PROMOTION
    with p_cols2[1]:
        st.markdown(f"**{_display_key_insight(lang, '📢 Promotion (促销)', '📢 Promotion')}**")
        with st.container(border=True):
            for br in brand_rows:
                st.markdown(f"**{br['brand']}**: {_display_key_insight(lang, 'Ad spend:', '广告投入:')} {br['ad_level']}")
                profile = br.get("profiles", {})
                if isinstance(profile, dict):
                    bm = profile.get("competitive_advantage", "")
                    if bm:
                        st.markdown(f"- {bm[:60]}...")
                st.markdown("")

    # ── 4P Summary ──
    st.markdown("---")
    top_brand = max(brand_rows, key=lambda x: x["avg_rating"])
    cheap_brand = min(brand_rows, key=lambda x: x["avg_price"])
    st.success(_display_key_insight(lang,
        f"**4P Summary:** {top_brand['brand']} leads in product quality (rating {top_brand['avg_rating']}/5). "
        f"{cheap_brand['brand']} anchors the market at AED {cheap_brand['price_min']:,}. "
        f"Total {len(brand_rows)} brands competing in {detected_category} category.",
        f"**4P 总结:** {top_brand['brand']} 产品质量领先(评分{top_brand['avg_rating']}/5)。"
        f"{cheap_brand['brand']} 价格锚定 AED {cheap_brand['price_min']:,}。"
        f"共 {len(brand_rows)} 个品牌在 {detected_category} 品类竞争。"))


# ══════════════════════════════════════════════════
#  SECTION 5: USER ANALYSIS
# ══════════════════════════════════════════════════
def render_user_analysis(selected_brands: list, brand_product_map: dict,
                         info_f: pd.DataFrame, sentiment_f: pd.DataFrame, lang: str):
    """Display user personas, brand-level sentiment, keywords."""
    st.subheader(_display_key_insight(lang,
        "User Analysis", "用户分析", "تحليل المستخدم"))

    # ── Brand-level Sentiment Aggregation ──
    if not sentiment_f.empty:
        sent_rows = []
        for brand in selected_brands:
            bp = _brand_products(brand, info_f)
            if bp.empty:
                continue
            prod_names = bp["product_name"].tolist()
            brand_sent = sentiment_f[sentiment_f["product_name"].isin(prod_names)]
            if brand_sent.empty:
                continue
            sent_rows.append({
                "brand": _format_brand(brand),
                "positive_pct": brand_sent["positive_pct"].mean(),
                "negative_pct": brand_sent["negative_pct"].mean(),
                "sample_count": int(brand_sent["sample_review_count"].sum()),
            })

        if sent_rows:
            df_sent = pd.DataFrame(sent_rows)
            col1, col2 = st.columns(2)
            with col1:
                fig = go.Figure()
                fig.add_trace(go.Bar(name="Positive %", x=df_sent["brand"], y=df_sent["positive_pct"],
                                     marker_color="#00BFA6"))
                fig.add_trace(go.Bar(name="Negative %", x=df_sent["brand"], y=df_sent["negative_pct"],
                                     marker_color="#FF6B6B"))
                fig.update_layout(barmode="group",
                                  title=_display_key_insight(lang, "Brand Sentiment Comparison", "品牌情感对比"),
                                  paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF", height=300)
                st.plotly_chart(fig, key="company_sentiment", use_container_width=True)

            with col2:
                st.markdown(f"**{_display_key_insight(lang, 'Sentiment Summary', '情感总结')}**")
                best_sent = df_sent.loc[df_sent["positive_pct"].idxmax()]
                worst_sent = df_sent.loc[df_sent["negative_pct"].idxmax()]
                st.info(_display_key_insight(lang,
                    f"**Best:** {best_sent['brand']} ({best_sent['positive_pct']:.0f}% positive)\n"
                    f"**Needs Improvement:** {worst_sent['brand']} ({worst_sent['negative_pct']:.0f}% negative)",
                    f"**最佳:** {best_sent['brand']} ({best_sent['positive_pct']:.0f}% 正面)\n"
                    f"**需改进:** {worst_sent['brand']} ({worst_sent['negative_pct']:.0f}% 负面)"))

    # ── Product Persona Cards ──
    st.markdown("---")
    st.markdown(f"**{_display_key_insight(lang, 'Target User Personas', '目标用户画像')}**")
    persona_map = _get_persona_map()
    ucols = st.columns(min(3, len(info_f)))
    for i, (_, row) in enumerate(info_f.iterrows()):
        with ucols[i % 3]:
            p = persona_map.get(row["product_name"], {"age": "—", "region": "—",
                                                      "scene": "—", "pain": "—", "expect": "—"})
            st.markdown(f"""
            <div style="padding:10px; border-radius:6px; border:1px solid #E5E7EB; background:#FFFFFF; font-size:0.8rem; margin-bottom:8px;">
                <div style="font-weight:600; color:#1E293B;">{row['product_name']}</div>
                <div style="color:#6B7280; margin-top:4px;">Age {p['age']} · {p['region']}</div>
                <div style="color:#6B7280;">{p['scene']}</div>
                <div style="color:#B91C1C; margin-top:4px;">{p['pain']}</div>
                <div style="color:#2D5A5E; margin-top:2px;">{p['expect']}</div>
            </div>
            """, unsafe_allow_html=True)

    # ── Keywords from Sentiment ──
    if not sentiment_f.empty:
        st.markdown("---")
        st.markdown(f"**{_display_key_insight(lang, 'User Preference Keywords', '用户偏好关键词')}**")
        for brand in selected_brands:
            bp = _brand_products(brand, info_f)
            if bp.empty:
                continue
            prod_names = bp["product_name"].tolist()
            brand_sent = sentiment_f[sentiment_f["product_name"].isin(prod_names)]
            if brand_sent.empty:
                continue
            latest = brand_sent.sort_values("date").groupby("product_name").last().reset_index()
            pos_kws = []
            neg_kws = []
            for _, sr in latest.iterrows():
                pk = sr.get("top_positive_keywords", "")
                nk = sr.get("top_negative_keywords", "")
                if pd.notna(pk) and str(pk).strip():
                    pos_kws.append(str(pk))
                if pd.notna(nk) and str(nk).strip():
                    neg_kws.append(str(nk))
            if pos_kws or neg_kws:
                with st.expander(f"{_format_brand(brand)} {_display_key_insight(lang, 'Keywords', '关键词')}"):
                    st.markdown(f"**{_display_key_insight(lang, 'Positive', '正面')}**: {'; '.join(pos_kws) if pos_kws else '—'}")
                    st.markdown(f"**{_display_key_insight(lang, 'Negative', '负面')}**: {'; '.join(neg_kws) if neg_kws else '—'}")


def _get_persona_map() -> dict:
    """Return the persona map (copied from app_demo.py for reuse)."""
    return {
        "Apple AirPods Pro 2": {"age": "25-40", "gender": "Mixed", "region": "UAE/KSA", "scene": "Commute, Office, Fitness", "pain": "Wants seamless Apple ecosystem + premium ANC", "expect": "Effortless pairing, top noise cancellation"},
        "Samsung Galaxy Buds2 Pro": {"age": "22-38", "gender": "Mixed", "region": "KSA/UAE", "scene": "Gaming, Workouts, Travel", "pain": "Seeks Hi-Fi audio with Samsung integration", "expect": "Low latency, durable build, IPX7"},
        "Sony WH-1000XM5": {"age": "28-50", "gender": "Male-skew", "region": "GCC All", "scene": "Business travel, Home office", "pain": "Needs best-in-class ANC for focus", "expect": "40h battery, premium comfort, LDAC"},
        "Anker Soundcore Liberty 4 NC": {"age": "20-35", "gender": "Mixed", "region": "KSA/UAE", "scene": "Commute, Gym, Daily", "pain": "Wants premium ANC at mid-range price", "expect": "Good ANC, spatial audio, long battery"},
        "Anker Soundcore Life P3": {"age": "18-30", "gender": "Mixed", "region": "Egypt/KSA", "scene": "Student, Daily commute", "pain": "Budget-friendly ANC, good value", "expect": "Custom EQ, decent ANC at low price"},
        "Samsung Galaxy S24 Ultra": {"age": "28-50", "gender": "Male-skew", "region": "KSA/UAE", "scene": "Business, Photography, Gaming", "pain": "Needs S Pen productivity + AI features", "expect": "Best Android camera, Galaxy AI"},
        "iPhone 15 Pro Max": {"age": "22-45", "gender": "Mixed", "region": "UAE/GCC", "scene": "Creative pro, Social media, Business", "pain": "Deep Apple ecosystem user", "expect": "A17 Pro power, ProRes video, iOS"},
        "Google Pixel 8 Pro": {"age": "25-40", "gender": "Male-skew", "region": "UAE", "scene": "Tech enthusiast, Photography", "pain": "Wants pure Android + AI photography", "expect": "7-year updates, Magic Editor, VPN"},
        "OnePlus 12": {"age": "20-35", "gender": "Male", "region": "KSA/India expat", "scene": "Gaming, Student, Tech lover", "pain": "Flagship specs at mid-range price", "expect": "100W charging, 16GB RAM, OxygenOS"},
        "Anker GaNPrime 737": {"age": "25-45", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Business travel, Home office", "pain": "Needs compact multi-device charging", "expect": "GaN tech, 3-port fast charge, safe"},
        "Samsung 65W Trio": {"age": "25-40", "gender": "Mixed", "region": "KSA/UAE", "scene": "Family, Home", "pain": "Wants Samsung ecosystem charging", "expect": "65W super fast charge, triple port"},
        "Belkin BoostCharge Pro": {"age": "30-50", "gender": "Mixed", "region": "UAE", "scene": "Office, Premium home", "pain": "Trusts Belkin brand, needs reliability", "expect": "Premium build, Apple compatible, safety"},
        "Ugreen Nexode 100W": {"age": "22-35", "gender": "Male", "region": "KSA/China expat", "scene": "Tech enthusiast, Travel", "pain": "Wants high power density at good price", "expect": "100W total, compact, good value"},
        "Anker PowerCore 737": {"age": "22-40", "gender": "Mixed", "region": "UAE/KSA", "scene": "Travel, Outdoor, Business", "pain": "Needs high capacity portable power", "expect": "Powerful 140W, clear display, safe"},
        "Xiaomi 20000mAh": {"age": "18-30", "gender": "Male", "region": "KSA/India expat", "scene": "Student, Budget travel", "pain": "Wants affordable high capacity", "expect": "20K mAh, fast charging, low price"},
        "Samsung 10000mAh": {"age": "25-40", "gender": "Mixed", "region": "KSA/UAE", "scene": "Daily carry, Office", "pain": "Needs slim portable power", "expect": "Compact, 25W, wireless charging"},
        "Ugreen 145W Power Bank": {"age": "25-40", "gender": "Male", "region": "UAE/KSA", "scene": "Laptop user, Digital nomad", "pain": "Needs laptop charging on the go", "expect": "145W USB-C, large capacity"},
        "Anker Soundcore Motion X600": {"age": "22-38", "gender": "Mixed", "region": "KSA/UAE", "scene": "Outdoor, Beach, Home", "pain": "Wants room-filling sound portable", "expect": "Spatial audio, 12h battery, IPX7"},
        "JBL Charge 5": {"age": "20-40", "gender": "Mixed", "region": "GCC All", "scene": "Beach, Pool, Outdoor", "pain": "Trusted brand for outdoor audio", "expect": "20h battery, IP67, JBL signature sound"},
        "Sony SRS-XG300": {"age": "25-45", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Party, Outdoor gathering", "pain": "Wants powerful bass + long battery", "expect": "25h battery, X-Balanced speaker, Mega Bass"},
        "Marshall Emberton III": {"age": "22-40", "gender": "Mixed", "region": "UAE", "scene": "Lifestyle, Home decor", "pain": "Seeks iconic design + good sound", "expect": "Marshall signature, compact, 20h+"},
        "eufy RoboVac X9 Pro": {"age": "28-50", "gender": "Mixed", "region": "UAE/KSA", "scene": "Smart home, Family", "pain": "Wants hands-free cleaning", "expect": "LiDAR mapping, self-empty, good mopping"},
        "Xiaomi Robot Vacuum X20": {"age": "25-40", "gender": "Mixed", "region": "KSA/China expat", "scene": "Tech-savvy home, Budget", "pain": "Wants advanced features at good price", "expect": "LDS navigation, strong suction, mopping"},
        "Roborock Q Revo": {"age": "28-45", "gender": "Mixed", "region": "UAE", "scene": "Premium smart home", "pain": "Seeks best-in-class robot vacuum", "expect": "AI obstacle avoidance, auto mop washing"},
        "iRobot Roomba Combo j9+": {"age": "30-55", "gender": "Mixed", "region": "UAE/KSA", "scene": "Family home, Large space", "pain": "Trusts iRobot brand", "expect": "Auto-empty, smart mapping, reliable"},
        "eufy SoloCam S340": {"age": "28-50", "gender": "Male-skew", "region": "KSA/UAE", "scene": "Home security, Villa", "pain": "Wants wire-free outdoor security", "expect": "4K, solar powered, no subscription"},
        "Ring Stick Up Cam Pro": {"age": "25-45", "gender": "Mixed", "region": "UAE/KSA", "scene": "Villa, Apartment entrance", "pain": "Wants Alexa ecosystem integration", "expect": "1080p, two-way talk, Ring Protect"},
        "EZVIZ C8W Pro": {"age": "25-40", "gender": "Male", "region": "KSA", "scene": "Home perimeter, Warehouse", "pain": "Needs reliable night surveillance", "expect": "4MP, color night vision, pan/tilt"},
        "Xiaomi CW400": {"age": "22-38", "gender": "Mixed", "region": "KSA/China expat", "scene": "Budget home security", "pain": "Wants affordable smart camera", "expect": "2K, AI detection, Mi Home app"},
        "Nebula Mars 3": {"age": "22-40", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Camping, Outdoor movie", "pain": "Needs portable outdoor projector", "expect": "1000 lumens, built-in battery, Android TV"},
        "Xiaomi Smart Projector 2": {"age": "25-40", "gender": "Mixed", "region": "KSA/China expat", "scene": "Home theater, Apartment", "pain": "Wants affordable home cinema", "expect": "1080p, auto focus, MIUI TV"},
        "Samsung Freestyle": {"age": "28-45", "gender": "Mixed", "region": "UAE", "scene": "Lifestyle, Travel, Gaming", "pain": "Wants ultra-portable premium projector", "expect": "Auto keystone, Gaming mode, 360 speaker"},
        "JMGO N1 Ultra": {"age": "25-45", "gender": "Male", "region": "UAE/KSA", "scene": "Home cinema enthusiast", "pain": "Seeks premium 4K projection", "expect": "4K, triple laser, gimbal design"},
        "Anker SOLIX C1000": {"age": "30-55", "gender": "Male-skew", "region": "UAE/KSA", "scene": "Camping, Backup power, Outdoor work", "pain": "Needs reliable portable power station", "expect": "Fast charging, long cycle life, safe"},
        "EcoFlow Delta 2": {"age": "28-50", "gender": "Male", "region": "UAE", "scene": "Off-grid, RV, Emergency", "pain": "Wants fast solar charging", "expect": "1kWh, 1800W AC, 0-80% in 50min"},
        "Jackery Explorer 1000": {"age": "30-55", "gender": "Mixed", "region": "KSA/UAE", "scene": "Camping, RV, Home backup", "pain": "Trusts Jackery brand for reliability", "expect": "1000Wh, pure sine wave, portable"},
        "Bluetti AC200MAX": {"age": "35-60", "gender": "Male", "region": "UAE/KSA", "scene": "Heavy off-grid, Construction", "pain": "Needs massive capacity for heavy use", "expect": "2048Wh, 2200W AC, expandable"},
    }


# ══════════════════════════════════════════════════
#  SECTION 6: BUSINESS MODEL
# ══════════════════════════════════════════════════
def render_business_model(selected_brands: list, brand_product_map: dict, lang: str):
    """Display business model, revenue breakdown, lessons."""
    st.subheader(_display_key_insight(lang,
        "Business Model Analysis", "商业模式分析", "تحليل نموذج الأعمال"))

    biz_data = []
    for brand in selected_brands:
        profile = get_company_profile(brand)
        if not profile:
            continue
        biz_data.append({
            "brand": _format_brand(brand),
            "business_model": profile.get("business_model", "—"),
            "profit_model": profile.get("profit_model", "—"),
            "revenue_split": profile.get("revenue_split", "—"),
            "competitive_advantage": profile.get("competitive_advantage", "—"),
            "key_products": ", ".join(profile.get("key_products", [])),
        })

    if not biz_data:
        st.info(_display_key_insight(lang,
            "No business model data available.", "暂无商业模式数据。"))
        return

    # ── Business Model Cards ──
    for item in biz_data:
        with st.expander(f"**{item['brand']}** — {_display_key_insight(lang, 'Business Model', '商业模式')}", expanded=True):
            bc1, bc2 = st.columns(2)
            with bc1:
                st.markdown(f"**{_display_key_insight(lang, 'Core Business Model', '核心商业模式')}**")
                st.markdown(item["business_model"])
                st.markdown("")
                st.markdown(f"**{_display_key_insight(lang, 'Profit Model', '盈利模式')}**")
                st.markdown(item["profit_model"])
            with bc2:
                st.markdown(f"**{_display_key_insight(lang, 'Revenue Structure', '收入结构')}**")
                st.markdown(item["revenue_split"])
                st.markdown("")
                st.markdown(f"**{_display_key_insight(lang, 'Competitive Advantage', '竞争优势')}**")
                st.markdown(item["competitive_advantage"])

            # ── Key Takeaways for This Brand ──
            takeaways = _generate_business_takeaways(item, lang)
            st.markdown("---")
            st.success(takeaways)

    # ── Cross-brand Comparison ──
    if len(biz_data) >= 2:
        st.markdown("---")
        st.markdown(f"**{_display_key_insight(lang, 'Cross-Brand Comparison', '跨品牌对比借鉴')}**")

        # Build comparison table
        comp_rows = []
        for item in biz_data:
            comp_rows.append({
                _display_key_insight(lang, "Brand", "品牌"): item["brand"],
                _display_key_insight(lang, "Products", "产品线"): item["key_products"],
                _display_key_insight(lang, "Revenue Model", "盈利模式"): item["profit_model"][:60] + "..." if len(item["profit_model"]) > 60 else item["profit_model"],
                _display_key_insight(lang, "Key Advantage", "核心优势"): item["competitive_advantage"][:60] + "..." if len(item["competitive_advantage"]) > 60 else item["competitive_advantage"],
            })
        st.dataframe(pd.DataFrame(comp_rows), use_container_width=True, hide_index=True)


def _generate_business_takeaways(item: dict, lang: str) -> str:
    """Generate business model takeaways for a brand."""
    brand = item["brand"]
    bm = item.get("business_model", "")
    pa = item.get("profit_model", "")

    if lang == "zh":
        if "电商" in bm or "Amazon" in bm or "DTC" in bm or "d2c" in bm.lower():
            return f"**{brand} 可借鉴:** DTC电商模式降低渠道成本，利用Amazon平台杠杆效应扩大规模。"
        if "订阅" in bm or "服务" in pa or "订阅" in pa:
            return f"**{brand} 可借鉴:** 硬件获客+服务订阅(Recurring Revenue)模式，提升用户生命周期价值。"
        if "溢价" in bm or "品牌" in bm:
            return f"**{brand} 可借鉴:** 品牌溢价战略，通过产品差异化和品牌建设支撑高定价。"
        if "生态" in bm or "生态" in pa:
            return f"**{brand} 可借鉴:** 生态锁定战略，多产品协同提升用户转换成本和复购率。"
        return f"**{brand} 可借鉴:** {pa[:80]}..."
    elif lang == "en":
        return f"**Takeaway from {brand}:** {pa[:80]}..."
    else:
        return f"**{brand}:** {pa[:80]}..."
