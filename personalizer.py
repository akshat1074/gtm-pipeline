"""
AI-Powered Email Personalizer
Uses Groq API (free) to generate hyper-personalized cold outreach emails.
Swap GROQ for Claude API by changing the client — same interface.
"""

import os
import json
import time
from groq import Groq

# ── Config ────────────────────────────────────────────────────────────────────

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "your_groq_api_key_here")
MODEL = "llama-3.3-70b-versatile"  # Fast, free, high quality. Swap with claude-sonnet-4-20250514 for prod.

# Surface Labs ICP context — edit this to target any product
SENDER_CONTEXT = {
    "sender_name": "Alex",
    "company": "Surface Labs",
    "product": "Lead Operations Center",
    "value_prop": "unifies lead capture, qualification, routing, and follow-up — so B2B marketing teams spend 80% less time on manual ops",
    "social_proof": "backed by YC and Dharmesh Shah (HubSpot co-founder), processing 50K+ leads/month for B2B SaaS teams",
    "cta": "open to a 15-min call this week to see if it's relevant for your team?"
}

# ── Email Generation ──────────────────────────────────────────────────────────

def generate_email(company: dict, variant: str = "pain") -> dict:
    """
    Generate a personalized cold email for a company.
    
    variant options:
    - "pain"     → lead with their specific pain point
    - "insight"  → lead with a relevant industry observation  
    - "founder"  → founder-to-founder angle
    """

    client = Groq(api_key=GROQ_API_KEY)

    prompt = build_prompt(company, variant)

    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert B2B cold email copywriter. "
                        "You write emails that are short (under 100 words), specific, human, and not salesy. "
                        "You never use generic phrases like 'hope this finds you well' or 'I wanted to reach out'. "
                        "You always respond ONLY with a valid JSON object, no markdown, no explanation."
                    )
                },
                {
                    "role": "user",
                    "content": prompt
                }
            ],
            temperature=0.85,
            max_tokens=500,
        )

        raw = response.choices[0].message.content.strip()

        # Strip markdown fences if model adds them
        if raw.startswith("```"):
            raw = raw.split("```")[1]
            if raw.startswith("json"):
                raw = raw[4:]
        raw = raw.strip()

        email_data = json.loads(raw)
        email_data["company"] = company["name"]
        email_data["website"] = company.get("website", "")
        email_data["founder"] = company["founders"][0] if company.get("founders") else "Founder"
        email_data["variant"] = variant

        return email_data

    except json.JSONDecodeError as e:
        print(f"  ⚠️  JSON parse error for {company['name']}: {e}")
        return fallback_email(company)
    except Exception as e:
        print(f"  ⚠️  API error for {company['name']}: {e}")
        return fallback_email(company)


def build_prompt(company: dict, variant: str) -> str:
    """Build a rich prompt with company context."""

    founders_str = ", ".join(company.get("founders", ["the founder"]))
    tags_str = ", ".join(company.get("tags", []))

    base_context = f"""
Company: {company['name']}
One-liner: {company['description']}
About: {company.get('long_description', '')}
Founders: {founders_str}
Stage: {company.get('stage', 'early stage')}
Team size: {company.get('team_size', 'small')}
Tags: {tags_str}
Location: {company.get('location', '')}

Sender: {SENDER_CONTEXT['sender_name']} from {SENDER_CONTEXT['company']}
Product: {SENDER_CONTEXT['product']} — {SENDER_CONTEXT['value_prop']}
Social proof: {SENDER_CONTEXT['social_proof']}
CTA: {SENDER_CONTEXT['cta']}
"""

    variant_instructions = {
        "pain": (
            "Write a cold email that leads with a specific pain point this company likely faces "
            "given their product and stage. Make it feel like you did your homework. "
            "Keep it under 90 words. First name basis. No subject line fluff."
        ),
        "insight": (
            "Write a cold email that opens with a sharp, specific insight relevant to their space "
            "or stage. Then connect it to how Surface Labs solves something relevant. "
            "Keep it under 90 words. Conversational, not corporate."
        ),
        "founder": (
            "Write a founder-to-founder cold email. Acknowledge what they're building, "
            "mention something specific about their product, then make the connection to Surface Labs briefly. "
            "Keep it under 85 words. Warm but direct."
        )
    }

    instruction = variant_instructions.get(variant, variant_instructions["pain"])

    return f"""
{base_context}

Instructions: {instruction}

Respond ONLY with this JSON structure (no markdown, no extra text):
{{
  "subject": "email subject line (under 8 words, no clickbait)",
  "body": "full email body",
  "first_name": "first name of primary founder to address",
  "personalization_hook": "one sentence explaining what specific detail you used to personalize this"
}}
"""


def fallback_email(company: dict) -> dict:
    """Fallback email if API fails."""
    first_name = company["founders"][0].split()[0] if company.get("founders") else "Hi"
    return {
        "company": company["name"],
        "website": company.get("website", ""),
        "founder": company["founders"][0] if company.get("founders") else "",
        "subject": f"lead ops for {company['name']}",
        "body": (
            f"Hey {first_name},\n\n"
            f"Saw what you're building at {company['name']} — impressive.\n\n"
            f"We built Surface Labs to help B2B teams like yours spend 80% less time on manual lead ops "
            f"(routing, qualification, follow-ups). Backed by YC + Dharmesh Shah.\n\n"
            f"Worth a 15-min call this week?\n\nAlex"
        ),
        "first_name": first_name,
        "personalization_hook": "Generic fallback — API was unavailable",
        "variant": "fallback"
    }


def generate_batch(companies: list[dict], variant: str = "pain", delay: float = 1.2) -> list[dict]:
    """
    Generate emails for a list of companies with rate limiting.
    Groq free tier: ~30 req/min — delay keeps us safe.
    """
    emails = []
    total = len(companies)

    print(f"\n✉️  Generating {total} personalized emails (variant: {variant})...")
    print("─" * 50)

    for i, company in enumerate(companies, 1):
        print(f"  [{i}/{total}] {company['name']}...", end=" ")
        email = generate_email(company, variant)
        emails.append(email)
        print(f"✓  Subject: \"{email.get('subject', '')}\"")

        if i < total:
            time.sleep(delay)  # Rate limit buffer

    print(f"\n✅ Generated {len(emails)} emails")
    return emails
