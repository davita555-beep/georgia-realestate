import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IN_FILE = ROOT / "data" / "analyst_report.json"
OUT_FILE = ROOT / "data" / "verified_report.json"

def run():
    if not IN_FILE.exists():
        print(f"Missing {IN_FILE} — run analyst_agent.py first")
        return

    report = json.loads(IN_FILE.read_text(encoding="utf-8"))
    raw_deals = report.get("top_deals", [])

    approved = []
    rejected = []

    for d in raw_deals:
        reasons = []
        area = d.get("area_m2") or 0
        price = d.get("price_usd") or 0
        ppsqm = d.get("usd_per_sqm") or 0
        median = d.get("district_median") or 0

        if area < 20 or area > 400:
            reasons.append(f"unusual area ({area} m2)")
        if not d.get("href"):
            reasons.append("missing listing URL")
        if median and ppsqm < median * 0.45:
            reasons.append(f"extreme outlier ({ppsqm}/m2 vs median {median}/m2)")
        if area > 0 and abs((price / area) - ppsqm) > 50:
            reasons.append("price/area math mismatch")

        if reasons:
            rejected.append({**d, "reject_reasons": reasons})
        else:
            approved.append(d)

    verified = {
        "usd_gel_rate": report.get("usd_gel_rate"),
        "districts": report.get("districts", {}),
        "approved_deals": approved,
        "rejected_count": len(rejected),
    }
    OUT_FILE.write_text(json.dumps(verified, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"QA Supervisor: approved {len(approved)} deals | rejected {len(rejected)} suspicious listings")
    print(f"Saved -> {OUT_FILE}")

if __name__ == "__main__":
    run()
