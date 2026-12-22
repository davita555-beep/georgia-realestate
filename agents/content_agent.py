import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IN_FILE = ROOT / "data" / "verified_report.json"
OUT_FILE = ROOT / "data" / "content_drafts.json"

def run():
    if not IN_FILE.exists():
        print(f"Missing {IN_FILE} — run qa_supervisor.py first")
        return

    data = json.loads(IN_FILE.read_text(encoding="utf-8"))
    districts = data.get("districts", {})
    deals = data.get("approved_deals", [])

    # Sort districts by sample size for market summary post
    top_districts = sorted(districts.items(), key=lambda x: x[1]["sample_size"], reverse=True)[:5]

    ka_lines = ["თბილისის უძრავი ქონების ბაზრის მიმოხილვა (tbilisiprice.ge)", ""]
    en_lines = ["Tbilisi Real Estate Market Snapshot (tbilisiprice.ge)", ""]

    for name, info in top_districts:
        ka_lines.append(f"• {name}: ${info['median_usd_per_sqm']}/მ² ({info['sample_size']} განცხადება)")
        en_lines.append(f"• {name}: ${info['median_usd_per_sqm']}/m² ({info['sample_size']} listings)")

    deal_posts = []
    for d in deals[:3]:
        url = f"https://home.ss.ge{d['href']}"
        deal_posts.append({
            "listing_id": d["listing_id"],
            "district": d["district"],
            "post_ka": (
                f"საინტერესო შეთავაზება: {d['district']}\n"
                f"ფართი: {d['area_m2']} მ² | ფასი: ${d['price_usd']:,} (${d['usd_per_sqm']}/მ²)\n"
                f"რაიონის მედიანაზე {d['discount_pct']}%-ით დაბალი ფასი (მედიანა: ${d['district_median']}/მ²)\n"
                f"წყარო: {url}"
            ),
            "post_en": (
                f"Below-market deal in {d['district']}\n"
                f"Area: {d['area_m2']} m² | Price: ${d['price_usd']:,} (${d['usd_per_sqm']}/m²)\n"
                f"{d['discount_pct']}% below district median (${d['district_median']}/m²)\n"
                f"Listing: {url}"
            ),
        })

    drafts = {
        "market_summary_ka": "\n".join(ka_lines),
        "market_summary_en": "\n".join(en_lines),
        "deal_posts": deal_posts,
    }
    OUT_FILE.write_text(json.dumps(drafts, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Content Agent: drafted 1 market summary + {len(deal_posts)} deal posts")
    print(f"Saved -> {OUT_FILE}")
    print("\n--- Preview (Georgian) ---")
    print(drafts["market_summary_ka"])

if __name__ == "__main__":
    run()
