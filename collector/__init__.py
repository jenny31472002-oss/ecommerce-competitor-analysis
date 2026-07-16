"""
Collector orchestrator for Amazon.ae real data.
Usage: from collector import run_collection
"""
import logging
import os
import sys

from collector.catalog import CATEGORY_CATALOG
from collector.rainforest_client import ScrapingdogAPI
from collector.rainforest_client import extract_product_data as parse_product
from collector.rainforest_client import extract_reviews_from_product as parse_reviews
from collector.csv_writer import (
    write_product_info,
    write_competitor_data,
    write_reviews,
    write_sentiment,
    analyze_sentiment,
)

logger = logging.getLogger(__name__)

# ─── Optional VADER for better sentiment ───
try:
    import nltk
    nltk.data.find("sentiment/vader_lexicon.zip")
    from nltk.sentiment import SentimentIntensityAnalyzer
    _vader = SentimentIntensityAnalyzer()
except (ImportError, LookupError):
    _vader = None


def run_collection(
    api_key: str = "",
    categories: list[str] | None = None,
    max_reviews_per_product: int = 10,
    progress_callback=None,
) -> dict:
    """Main entry point: fetch real data from Scrapingdog API and update CSVs.

    Args:
        api_key: Scrapingdog API key (default: from env or st.secrets)
        categories: List of category names to refresh (default: all)
        max_reviews_per_product: Max reviews to fetch per product
        progress_callback: Optional fn(msg, pct) for UI progress

    Returns:
        dict with stats: products_updated, products_failed, categories, total_api_calls
    """
    api_key = api_key or os.environ.get("SCRAPINGDOG_API_KEY", "")
    if not api_key:
        return {"error": "No SCRAPINGDOG_API_KEY configured"}

    api = ScrapingdogAPI(api_key)
    stats = {
        "products_updated": 0,
        "products_failed": 0,
        "categories": [],
        "total_api_calls": 0,
    }

    target_cats = categories or list(CATEGORY_CATALOG.keys())
    total_products = sum(len(CATEGORY_CATALOG[c]["products"]) for c in target_cats)
    processed = 0

    for cat_idx, cat in enumerate(target_cats):
        if cat not in CATEGORY_CATALOG:
            logger.warning(f"Unknown category: {cat}")
            continue

        cat_info = CATEGORY_CATALOG[cat]
        products = cat_info["products"]
        _progress(progress_callback, f"Processing {cat} ({len(products)} products)...", cat_idx * 10)

        product_results = []

        for p in products:
            asin = p.get("asin", "")
            prod_data = {"catalog": p, "api": None, "reviews": [], "sentiment": None}

            if asin:
                # Fetch product detail (includes customer_reviews on Scrapingdog)
                resp = api.product_detail(asin)
                stats["total_api_calls"] += 1
                api_data = parse_product(resp) if not resp.get("_error") else {}
                if api_data and api_data.get("title"):
                    prod_data["api"] = api_data
                    stats["products_updated"] += 1

                    # Scrapingdog product endpoint already returns customer_reviews
                    raw_reviews = api_data.get("customer_reviews_raw", [])
                    rev_list = parse_reviews(resp)
                    prod_data["reviews"] = rev_list[:max_reviews_per_product]

                    # Sentiment analysis
                    prod_data["sentiment"] = _do_sentiment(rev_list[:max_reviews_per_product])

                    logger.info(f"  ✓ {p['name']}: AED {api_data.get('price', '?')}, "
                                f"rating {api_data.get('rating', '?')}")
                else:
                    logger.warning(f"  ✗ {p['name']}: API returned no data (ASIN: {asin})")
                    stats["products_failed"] += 1
                    # Still set defaults
                    prod_data["api"] = {}
                    prod_data["sentiment"] = _empty_sentiment()
            else:
                logger.warning(f"  - {p['name']}: No ASIN configured, using catalog defaults")
                stats["products_failed"] += 1
                prod_data["api"] = {}
                prod_data["sentiment"] = _empty_sentiment()

            product_results.append(prod_data)
            processed += 1
            pct = int(cat_idx * 100 / len(target_cats)) if target_cats else 0
            _progress(progress_callback, f"  {p['name']}", pct)

        # Write all 4 CSV files for this category
        write_product_info(cat, product_results)
        write_competitor_data(cat, product_results)

        all_reviews_raw = []
        all_sentiments = []
        for pr in product_results:
            for r in pr.get("reviews", []):
                all_reviews_raw.append({"product_name": pr["catalog"]["name"], "body": r.get("body", "")})
            sent = pr.get("sentiment") or _empty_sentiment()
            sent["product_name"] = pr["catalog"]["name"]
            all_sentiments.append(sent)

        write_reviews(cat, all_reviews_raw)
        write_sentiment(cat, all_sentiments)
        stats["categories"].append(cat)

    _progress(progress_callback, "Done!", 100)
    return stats


def _progress(callback, msg, pct):
    if callback:
        callback(msg, pct)
    else:
        print(f"[{pct}%] {msg}")


def _empty_sentiment():
    return {
        "positive_pct": 0, "neutral_pct": 0, "negative_pct": 0,
        "top_positive_keywords": "", "top_negative_keywords": "",
        "sample_review_count": 0,
    }


def _do_sentiment(reviews: list[dict]) -> dict:
    """Run sentiment analysis on reviews."""
    if not reviews:
        return _empty_sentiment()

    if _vader:
        # Use VADER for better accuracy
        pos, neg, neu = 0, 0, 0
        all_pos_kws = []
        all_neg_kws = []
        for r in reviews:
            body = r.get("body", "")
            if not body:
                continue
            scores = _vader.polarity_scores(body)
            if scores["compound"] >= 0.05:
                pos += 1
            elif scores["compound"] <= -0.05:
                neg += 1
            else:
                neu += 1
            # Extract meaningful keywords
            words = body.lower().split()
            for w in words:
                if len(w) > 3:
                    if scores["compound"] >= 0.05:
                        all_pos_kws.append(w)
                    elif scores["compound"] <= -0.05:
                        all_neg_kws.append(w)

        total = len(reviews)
        from collections import Counter
        top_pos = ", ".join(w for w, _ in Counter(all_pos_kws).most_common(5)) if all_pos_kws else "insufficient data"
        top_neg = ", ".join(w for w, _ in Counter(all_neg_kws).most_common(5)) if all_neg_kws else "insufficient data"

        return {
            "positive_pct": round(pos / total * 100, 1),
            "neutral_pct": round(neu / total * 100, 1),
            "negative_pct": round(neg / total * 100, 1),
            "top_positive_keywords": top_pos,
            "top_negative_keywords": top_neg,
            "sample_review_count": total,
        }
    else:
        # Fallback to keyword-based
        from collector.csv_writer import analyze_sentiment
        return analyze_sentiment(reviews)
