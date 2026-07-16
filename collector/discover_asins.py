"""
One-time ASIN discovery script for Amazon.ae.
Searches Rainforest API for each product and outputs discovered ASINs.
"""
import json
import os
import sys

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from collector.catalog import CATEGORY_CATALOG, get_products_without_asins
from collector.rainforest_client import ScrapingdogAPI, extract_search_results


def discover_asins(api_key: str = ""):
    """Search amazon.ae for all products and find their ASINs."""
    api_key = api_key or os.environ.get("SCRAPINGDOG_API_KEY", "")
    if not api_key:
        print("ERROR: No SCRAPINGDOG_API_KEY configured.")
        print("Set it via environment variable or pass as argument.")
        print("Get a free key at: https://www.scrapingdog.com/")
        return

    api = ScrapingdogAPI(api_key)
    results = {}

    for cat, cat_info in CATEGORY_CATALOG.items():
        results[cat] = []
        for p in cat_info["products"]:
            name = p["name"]
            print(f"\n{cat.upper()} → Searching: {name}")

            # Try multiple search terms for better results
            search_terms = [name]
            # For known brand+model combos, try shorter variants
            if "Anker" in name or "eufy" in name or "Soundcore" in name or "Nebula" in name:
                short = name.replace("Anker ", "").replace("eufy ", "").replace("Soundcore ", "").replace("Nebula ", "")
                if short != name:
                    search_terms.append(short)

            found = None
            for term in search_terms:
                resp = api.search(term)
                results_list = extract_search_results(resp)

                if results_list:
                    # Basic fuzzy match on title
                    best = _best_match(name, results_list)
                    if best:
                        found = best
                        break

            if found:
                print(f"  → ASIN: {found['asin']} | Price: AED {found['price']} | Rating: {found['rating']} ({found['review_count']} reviews)")
                print(f"  → Title: {found['title'][:80]}...")
                results[cat].append({
                    "name": name,
                    "asin": found["asin"],
                    "discovered_price": found["price"],
                    "discovered_rating": found["rating"],
                    "discovered_reviews": found["review_count"],
                    "title": found["title"],
                })
            else:
                print(f"  → NOT FOUND on amazon.ae")
                results[cat].append({"name": name, "asin": ""})

    # Save results
    out_path = "discovered_asins.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    print(f"\n\nResults saved to {out_path}")
    print("\nCopy the ASINs into collector/catalog.py (the 'asin' field in each product dict).")
    print("Then delete the placeholder ASIN entries.")


def _best_match(search_name: str, results: list[dict]) -> dict | None:
    """Find the best matching product from search results, filtering out accessories."""
    sn = search_name.lower()

    # Filter out accessory titles
    accessory_keywords = [
        "case", "cover", "replacement", "accessories", "screen protector",
        "carry", "mount", "bracket", "cable", "adapter", "charger",
        "hold", "stand", "skin", "wrap", "tempered glass", "film",
        "pack of", "kit", "parts", "repair", "tool", "cleaner",
        "protector", "holster", "pouch", "bag", "strap", "armband",
        "renewed", "refurbished", "single left", "replacement left",
        "replacement right", "left ear", "right ear", "replacement part",
    ]

    # Filter: keep only real products (not accessories)
    real_products = []
    for r in results:
        title = (r.get("title") or "").lower()
        is_accessory = any(kw in title for kw in accessory_keywords)
        if not is_accessory:
            real_products.append(r)

    # Use filtered results for matching
    candidates = real_products or results

    # First pass: exact brand+model match
    for r in candidates:
        title = (r.get("title") or "").lower()
        sig_words = [w for w in sn.split() if len(w) > 2]
        if sig_words and all(w in title for w in sig_words):
            return r

    # Second pass: highest rating with > 0 reviews
    valid = [r for r in candidates if r.get("asin") and r.get("review_count", 0) > 0]
    if valid:
        return max(valid, key=lambda r: (r.get("rating", 0), r.get("review_count", 0)))

    # Third pass: first result with an ASIN
    for r in candidates:
        if r.get("asin"):
            return r

    return None


if __name__ == "__main__":
    api_key = sys.argv[1] if len(sys.argv) > 1 else ""
    discover_asins(api_key)
