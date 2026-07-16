# ⚡ GCC 竞品分析平台 v2.1

> **GCC (海湾阿拉伯国家合作委员会) 消费电子竞品分析平台**  
> 面向安克创新中东海外营销团队的产品通用型竞品分析工具  
> 数据源: Amazon.ae · 分析框架: 大厂 7 段式扩展版 · 三语支持: EN / AR / 中文

---

## 核心能力

| 能力 | 说明 |
|------|------|
| **任意产品输入** | 输入产品名或 ASIN，自动识别品类 |
| **三级竞品分类** | 🔴 核心竞品 / 🟢 标杆竞品 / 🟡 潜力竞品 |
| **7 段式分析框架** | 对标看板 → Summary → 商业洞察 → 产品能力 → VoC → 差距分析 → 策略建议 |
| **全维规格对比表** | 所有产品 × 全维度 HTML 对比表格，最优值绿色高亮 |
| **评论情感分析** | 情感趋势、正负面关键词、满意度对比 |
| **目标用户画像** | 年龄/性别/场景/痛点/期望 |
| **AI 策略生成** | Groq LLM + 用户自定义需求输入 → 可执行策略 JSON |
| **三语支持** | 🇬🇧 English / 🇸🇦 العربية / 🇨🇳 中文 |

---

## 快速开始

### 安装

```bash
pip install -r requirements.txt
```

### 配置 API Key

```bash
# .streamlit/secrets.toml
GROQ_API_KEY = "gsk_your_groq_api_key"
```

### 启动

```bash
streamlit run app_demo.py
```

访问 http://localhost:8501

---

## 项目结构

```
e-commerce-competitor-analysis/
├── app_demo.py                 # 主 Demo（含 7 段分析 + AI 策略）
├── requirements.txt            # Python 依赖
├── docs/
│   └── SPEC.md                 # 技术规格说明书 v2.1
├── data/
│   ├── earphone_competitor_data.csv
│   ├── earphone_product_info.csv
│   ├── earphone_reviews.csv
│   ├── earphone_reviews_sentiment.csv
│   ├── phone_competitor_data.csv
│   ├── phone_product_info.csv
│   ├── phone_reviews.csv
│   └── phone_reviews_sentiment.csv
└── .streamlit/
    └── secrets.toml            # API Key 配置
```

---

## 7 段式分析框架

| 段落 | 内容 | 图表 |
|------|------|------|
| **Sec 0: 🏆 对标看板** | 产品头部卡片 + 全维规格对比表 + 对标总结 | HTML 卡片/表格 |
| **Sec 1: 🎯 Summary** | 10 个 KPI 指标卡 + 4 段结构化洞察 | 指标卡 + markdown |
| **Sec 2: 📊 商业洞察** | 定位气泡图 + 价格分布 + Listing 质量 + BSR 趋势 + 市场份额 | 5 个 Plotly 图表 |
| **Sec 3: 🔬 产品能力** | 产品卡片 + 维度条形图网格 + 雷达图 + 用户画像 | N 个维条 + 雷达 |
| **Sec 3.5: 🗣️ VoC** | 情感趋势 + 正负面关键词 + 满意度对比 | 折线图 + 分组柱状图 |
| **Sec 4: 📋 差距分析** | SWOT 量化矩阵 + 优先级矩阵 + 差距雷达图 | 四宫格 + 雷达 |
| **Sec 5: 🚀 策略建议** | 短/中/长期各 3 条策略（含预期效果/衡量指标） | 三列策略卡片 |
| **Sec 6: 📎 附录** | 产品图片 + 评论抽样 + 情感汇总 + 数据来源 | 画廊 + 表格 |

---

## AI 策略生成 Tab3

- **用户输入框**：输入自定义业务需求，AI 按需定制
- **Groq LLM**：`llama-3.3-70b-versatile` 生成三段式策略
- **降级方案**：API 不可用时自动切换数据驱动的规则策略
- **每策略包含**：策略名称 → 执行步骤 → 预期效果 → 衡量指标 → 时间线
- **风险评估**：高/中/低概率标识 + 缓解措施

---

## 品类适配

| 品类 | 搜索关键词 | 特有维度 |
|------|-----------|---------|
| TWS 耳机 | earbuds, earphones, airpods, buds | battery_hours, anc_type, water_resistance, weight_g, connection |
| 手机 | smartphone, phone, galaxy, iphone, pixel, oneplus | processor, ram, storage, camera, screen, battery, os, weight, waterproof |

---

## 技术栈

- **前端**: Streamlit + Plotly + 自定义 CSS
- **数据**: Pandas + NumPy + Scikit-learn
- **AI**: Groq API (Llama 3.3 70B)
- **语言**: Python 3.8+

---

## 数据说明

- 当前使用**模拟数据**（示例产品：4 款耳机 + 4 款手机）
- 生产版本将接入 Amazon.ae 实时数据 + Scrapy 爬虫
- 情感数据为 13 周时间序列

---

## 视觉风格

- 消费电子品牌浅色主题（#F5F7FA 背景 / #00BFA6 主色）
- 卡片式布局，圆角 12px，轻微阴影
- 阿拉伯语自动 RTL 适配
- 三语切换按钮位于页面右上角

---

## 后续规划

- [ ] Amazon.ae 爬虫 + 三级分类自动归类
- [ ] FastAPI `/analysis/full` 后端端点
- [ ] PDF / Excel 报告导出
- [ ] Groq 策略增强（引用具体数据）
- [ ] Docker 部署
