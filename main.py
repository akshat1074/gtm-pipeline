"""
Surface Labs GTM Pipeline
─────────────────────────
AI-powered outbound system: Scrape → Enrich → Personalize → Export

Usage:
    python main.py                          # Run with sample data (no API key needed)
    python main.py --live                   # Scrape real YC companies
    python main.py --variant insight        # Use insight-led email variant
    python main.py --limit 20              # Process 20 companies
    python main.py --batch S24             # Target specific YC batch

Requirements:
    pip install groq requests beautifulsoup4
    export GROQ_API_KEY=your_key_here
"""

import argparse
import os
import sys

from scraper import scrape_yc_companies, get_sample_companies
from personalizer import generate_batch
from exporter import export_to_csv, export_preview


def main():
    parser = argparse.ArgumentParser(description="Surface Labs GTM Outbound Pipeline")
    parser.add_argument("--live", action="store_true", help="Scrape real YC data (vs sample)")
    parser.add_argument("--batch", default="W24", help="YC batch to target (default: W24)")
    parser.add_argument("--limit", type=int, default=5, help="Number of companies to process")
    parser.add_argument("--variant", default="pain", choices=["pain", "insight", "founder"],
                        help="Email variant strategy")
    parser.add_argument("--preview-only", action="store_true", help="Print preview, don't save CSV")
    args = parser.parse_args()

    print("\n🚀 Surface Labs GTM Pipeline")
    print("─" * 40)

    # ── Step 1: Get Companies ──────────────────────────────
    if args.live:
        companies = scrape_yc_companies(batch=args.batch, limit=args.limit)
    else:
        print("📦 Using sample data (run with --live to scrape YC)")
        companies = get_sample_companies()[:args.limit]

    if not companies:
        print("❌ No companies found. Exiting.")
        sys.exit(1)

    print(f"📋 Loaded {len(companies)} companies")

    # ── Step 2: Check API Key ──────────────────────────────
    api_key = os.getenv("GROQ_API_KEY", "")
    if not api_key or api_key == "your_groq_api_key_here":
        print("\n⚠️  No GROQ_API_KEY found.")
        print("   Get a free key at: https://console.groq.com")
        print("   Then run: export GROQ_API_KEY=your_key")
        print("\n   Running with DEMO MODE (showing company data only)...\n")
        demo_mode(companies)
        return

    # ── Step 3: Generate Personalized Emails ──────────────
    emails = generate_batch(companies, variant=args.variant)

    # ── Step 4: Preview ───────────────────────────────────
    export_preview(emails, n=3)

    # ── Step 5: Export CSV ────────────────────────────────
    if not args.preview_only:
        csv_path = export_to_csv(emails)
        print(f"\n✅ Pipeline complete!")
        print(f"   → Upload {csv_path} to Smartlead or Instantly to launch campaign")
        print(f"   → {len(emails)} personalized sequences ready")
    else:
        print("\n📌 Preview-only mode. CSV not saved.")


def demo_mode(companies: list[dict]):
    """Show pipeline output without API key."""
    print("=" * 60)
    print("DEMO: Companies loaded and ready for personalization")
    print("=" * 60)
    for c in companies:
        founders = ", ".join(c.get("founders", ["Unknown"]))
        print(f"\n  🏢 {c['name']} ({c.get('stage', 'N/A')})")
        print(f"     {c['description']}")
        print(f"     Founders: {founders}")
        print(f"     Website:  {c.get('website', 'N/A')}")
    print("\n─" * 40)
    print("Add your GROQ_API_KEY to generate personalized emails for all of these.")


if __name__ == "__main__":
    main()
