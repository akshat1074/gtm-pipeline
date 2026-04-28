"""
CSV Exporter
Outputs enriched leads + personalized emails to CSV
ready for upload to Smartlead / Instantly / HubSpot.
"""

import csv
import json
import os
from datetime import datetime


def export_to_csv(emails: list[dict], output_path: str = None) -> str:
    """
    Export emails to CSV formatted for Smartlead/Instantly upload.
    Columns match standard cold outreach tool import format.
    """

    if not output_path:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_path = f"output/leads_outbound_{timestamp}.csv"

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    fieldnames = [
        "first_name",
        "company_name",
        "website",
        "email_subject",
        "email_body",
        "personalization_hook",
        "variant",
        "founder_full_name",
    ]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for e in emails:
            writer.writerow({
                "first_name": e.get("first_name", ""),
                "company_name": e.get("company", ""),
                "website": e.get("website", ""),
                "email_subject": e.get("subject", ""),
                "email_body": e.get("body", ""),
                "personalization_hook": e.get("personalization_hook", ""),
                "variant": e.get("variant", ""),
                "founder_full_name": e.get("founder", ""),
            })

    print(f"\n📄 Exported {len(emails)} leads → {output_path}")
    return output_path


def export_preview(emails: list[dict], n: int = 3):
    """Print a readable preview of generated emails."""

    print("\n" + "=" * 60)
    print("📬 EMAIL PREVIEW")
    print("=" * 60)

    for email in emails[:n]:
        print(f"\n🏢 Company:   {email.get('company')}")
        print(f"👤 To:        {email.get('first_name')} ({email.get('founder')})")
        print(f"🌐 Website:   {email.get('website')}")
        print(f"📌 Subject:   {email.get('subject')}")
        print(f"🎯 Hook used: {email.get('personalization_hook')}")
        print(f"\n--- EMAIL BODY ---")
        print(email.get("body", ""))
        print("-" * 60)
