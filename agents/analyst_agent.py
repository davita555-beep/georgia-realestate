import json
from pathlib import Path
from collections import defaultdict
import statistics
import urllib.request

ROOT = Path(__file__).resolve().parent.parent
LISTINGS_FILE = ROOT / "data" / "listings.json"
OUT_FILE = ROOT / "data" / "analyst_report.json"

def get_usd_gel_rate() -> float:
    try:
        url = "https://nbg.gov.ge/gw/api/ct/monetarypolicy/currencies/en/json/?currencies=USD"
        with urllib.request.urlopen(url, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            return float(data[0]["currencies"][0]["rate"])
    except Exception:
        return 2.75

def run():
    if not LISTINGS_FILE.exists():
        print(f"Missing {LISTINGS_FILE}")
        return

    raw = json.loads(LISTINGS_FILE.read_text(encoding="utf-8"))
    # Support both dict-keyed-by-id and {"listings": {...}} formats
    items = raw.get("listings", raw) if isinstance(raw, dict) else raw
    entries = items.values() if isinstance(items, dict) else items

    rate = get_usd_gel_rate()
    print(f"Using USD/GEL rate: {rate:.4f}")

    by_district = defaultdict(list)
    for e in entries:
        if not isinstance(e, dict):
            continue
        ppsqm = e.get("price_per_sqm")
        district = e.get("subdistrict_name_ka") or e.get("subdistrict")
        area = e.get("area_m2")
        if not ppsqm or not district or not area:
            continue
        # Convert GEL -> USD if price_per_sqm is clearly in GEL
        usd_per_sqm = round(ppsqm / rate, 2) if ppsqm > 3000 else round(ppsqm, 2)
        if 400 <= usd_per_sqm <= 6000:
            by_district[district].append({
                "listing_id": e.get("listing_id"),
                "district": district,
                "area_m2": area,
                "usd_per_sqm": usd_per_sqm,
                "price_usd": round(usd_per_sqm * area),
                "condition": e.get("condition"),
                "project_type": e.get("project_type"),
                "href": e.get("href"),
            })

    summary = {}
    deals = []
    for district, listings in sorted(by_district.items()):
        if len(listings) < 10:
            continue
        prices = [x["usd_per_sqm"] for x in listings]
        median_usd = round(statistics.median(prices), 2)
        summary[district] = {
            "sample_size": len(listings),
            "median_usd_per_sqm": median_usd,
        }
        # Flag listings at least 15% below district median with a real URL
        for x in listings:
            if x["href"] and x["usd_per_sqm"] <= median_usd * 0.85:
                discount_pct = round((1 - x["usd_per_sqm"] / median_usd) * 100, 1)
                deals.append({**x, "district_median": median_usd, "discount_pct": discount_pct})

    deals.sort(key=lambda d: d["discount_pct"], reverse=True)
    report = {
        "usd_gel_rate": rate,
        "districts": summary,
        "top_deals": deals[:25],
    }
    OUT_FILE.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Analyzed {len(summary)} districts | Found {len(deals)} underpriced deals")
    print(f"Saved report -> {OUT_FILE}")
    print("\nTop 5 districts (USD/m2 median):")
    for d, info in list(summary.items())[:5]:
        print(f"  {d}: ${info['median_usd_per_sqm']}/m2 ({info['sample_size']} listings)")

if __name__ == "__main__":
    run()
