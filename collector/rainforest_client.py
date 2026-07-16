"""
Scrapingdog API client for Amazon.ae product data.
Docs: https://docs.scrapingdog.com/amazon-scraper-api/amazon-product-scraper
Free tier: 200 requests/month (1000 on signup), $0 at scale ($40/mo for 200K)
"""
import os
import re
import time
import json
import logging

try:
    import requests
except ImportError:
    requests = None

logger = logging.getLogger(__name__)

PRODUCT_URL = "https://api.scrapingdog.com/amazon/product"
SEARCH_URL = "https://api.scrapingdog.com/amazon/search"
REVIEWS_URL = "https://api.scrapingdog.com/amazon/reviews"
DEFAULT_DOMAIN = "ae"  # amazon.ae
DEFAULT_TIMEOUT = (15, 30)
MIN_REQUEST_INTERVAL = 0.5  # Scrapingdog has higher limits

# Free tier: 200 credits/month. Non-US domains cost 6 credits per call.
# So use product endpoint (already includes customer_reviews) and skip
# separate reviews API to save credits.


class ScrapingdogAPI:
    """Client for Scrapingdog Amazon API targeting amazon.ae."""

    def __init__(self, api_key: str = None):
        self.api_key = api_key or os.environ.get("SCRAPINGDOG_API_KEY", "")
        self._last_request_time = 0
        self._session = self._build_session()

    def _build_session(self):
        s = requests.Session()
        s.timeout = DEFAULT_TIMEOUT
        https_proxy = os.environ.get("HTTPS_PROXY") or os.environ.get("https_proxy", "")
        http_proxy = os.environ.get("HTTP_PROXY") or os.environ.get("http_proxy", "")
        if https_proxy or http_proxy:
            s.proxies = {
                "http": http_proxy or https_proxy,
                "https": https_proxy or http_proxy,
            }
        return s

    def _rate_limit(self):
        elapsed = time.time() - self._last_request_time
        if elapsed < MIN_REQUEST_INTERVAL:
            time.sleep(MIN_REQUEST_INTERVAL - elapsed)

    def _get(self, url: str, params: dict) -> dict:
        """Make a GET request with error handling."""
        if not self.api_key:
            return {"_error": "No API key configured"}

        params.setdefault("api_key", self.api_key)
        self._rate_limit()

        try:
            resp = self._session.get(url, params=params)
            self._last_request_time = time.time()

            if resp.status_code == 429:
                logger.warning("Scrapingdog rate limited (429)")
                return {"_error": "Rate limited"}

            # 402 = out of credits
            if resp.status_code == 402:
                msg = "Out of credits — upgrade at scrapingdog.com/pricing"
                logger.warning(msg)
                return {"_error": msg}

            resp.raise_for_status()
            return resp.json()

        except requests.exceptions.Timeout:
            logger.error("Scrapingdog request timed out")
            return {"_error": "Request timed out"}
        except requests.exceptions.RequestException as e:
            logger.error(f"Scrapingdog request failed: {e}")
            return {"_error": str(e)}
        except json.JSONDecodeError:
            logger.error("Scrapingdog returned invalid JSON")
            return {"_error": "Invalid JSON response"}

    def product_detail(self, asin: str, domain: str = DEFAULT_DOMAIN) -> dict:
        """Fetch product details by ASIN. Returns customer_reviews too."""
        return self._get(PRODUCT_URL, {"domain": domain, "asin": asin})

    def search(self, search_term: str, domain: str = DEFAULT_DOMAIN, page: int = 1) -> dict:
        """Search products on amazon.ae."""
        return self._get(SEARCH_URL, {
            "domain": domain,
            "query": search_term,
            "page": str(page),
        })

    def reviews(self, asin: str, domain: str = DEFAULT_DOMAIN, page: int = 1) -> dict:
        """Fetch reviews for a product. Each call costs credits so prefer
        using customer_reviews from product_detail when possible."""
        return self._get(REVIEWS_URL, {
            "domain": domain,
            "asin": asin,
            "page": str(page),
        })


def extract_product_data(api_response: dict) -> dict:
    """Extract useful fields from Scrapingdog product API response."""
    result = {
        "title": api_response.get("title", ""),
        "rating": _parse_float(api_response.get("average_rating", 0)),
        "review_count": _parse_int(api_response.get("total_reviews", 0)),
        "price": _parse_price(api_response.get("price", "0")),
        "list_price": 0,  # Scrapingdog doesn't reliably provide list price
        "seller_type": _extract_seller(api_response),
        "image_url": api_response.get("main_image", ""),
        "features": api_response.get("feature_bullets", []) or [],
        "description": api_response.get("description", ""),
        "bsr_rank": 0,  # Scrapingdog product endpoint doesn't return BSR
        "customer_reviews_raw": api_response.get("customer_reviews", []) or [],
    }
    return result


def extract_reviews_data(api_response: dict) -> list[dict]:
    """Extract reviews from a Scrapingdog reviews API response."""
    reviews = api_response.get("customer_reviews", []) or []
    result = []
    for r in reviews:
        result.append({
            "id": "",
            "title": r.get("title", ""),
            "body": r.get("review", r.get("review_snippet", "")),
            "rating": _parse_int(r.get("rating", 0)),
            "date": r.get("date", ""),
            "verified": False,
        })
    return result


def extract_reviews_from_product(api_response: dict) -> list[dict]:
    """Extract reviews embedded in the product detail response."""
    reviews = api_response.get("customer_reviews", []) or []
    result = []
    for r in reviews:
        result.append({
            "id": "",
            "title": r.get("review_title", ""),
            "body": r.get("review_snippet", ""),
            "rating": _parse_int(r.get("rating", 0)),
            "date": r.get("date", ""),
            "verified": False,
        })
    return result


def extract_search_results(api_response: dict) -> list[dict]:
    """Extract search results from Scrapingdog search response."""
    results = api_response.get("results", []) or api_response.get("search_results", []) or []
    parsed = []
    for r in results:
        parsed.append({
            "title": r.get("title", ""),
            "asin": r.get("asin", ""),
            "price": _parse_price(r.get("price", "0")),
            "rating": _parse_float(r.get("rating", 0)),
            "review_count": _parse_int(r.get("total_reviews", r.get("reviews", 0))),
            "image": r.get("image", r.get("main_image", "")),
            "is_prime": r.get("is_prime", False),
        })
    return parsed


def _parse_float(val) -> float:
    """Safely parse a value to float."""
    if isinstance(val, (int, float)):
        return float(val)
    try:
        return float(val)
    except (ValueError, TypeError):
        return 0.0


def _parse_int(val) -> int:
    """Safely parse a value to int. Handles comma-formatted strings like '3,338'."""
    if isinstance(val, int):
        return val
    if isinstance(val, float):
        return int(val)
    try:
        return int(float(str(val).replace(',', '')))
    except (ValueError, TypeError, AttributeError):
        return 0


def _parse_price(price_str: str) -> float:
    """Parse price string like 'AED 349' or '$49.99' to float."""
    if isinstance(price_str, (int, float)):
        return float(price_str)
    if not price_str:
        return 0.0
    # Handle numpy numeric types
    try:
        fv = float(price_str)
        return fv
    except (TypeError, ValueError):
        pass
    # Remove currency symbols and text, keep number
    try:
        cleaned = re.sub(r'[^\d.]', '', price_str.replace(',', ''))
    except (TypeError, AttributeError):
        return 0.0
    try:
        return float(cleaned) if cleaned else 0.0
    except ValueError:
        return 0.0


def _extract_seller(response: dict) -> str:
    """Extract seller name from response."""
    info = response.get("product_information", {}) or {}
    if isinstance(info, dict):
        for key in info:
            if not isinstance(key, str):
                continue
            if "seller" in key.lower() or "brand" in key.lower():
                val = info[key]
                if isinstance(val, str):
                    return val.strip()
                return str(val) if val else ""
    return ""
