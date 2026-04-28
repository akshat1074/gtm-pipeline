#  AI-Powered GTM Outbound Pipeline

An end-to-end outbound system that scrapes YC companies, enriches lead data, and generates hyper-personalized cold emails using AI — ready to upload to Smartlead or Instantly.

Built as a proof-of-work for B2B GTM engineering roles.

---

## What It Does

```
YC Directory → Lead Scraper → AI Personalizer (Groq/Claude) → CSV Export → Smartlead/Instantly
```

1. **Scrapes** Y Combinator company directory for B2B SaaS ICP companies
2. **Enriches** each lead with founder names, stage, description, team size
3. **Generates** personalized cold emails using AI (3 variants: pain / insight / founder-to-founder)
4. **Exports** CSV formatted for direct upload to Smartlead, Instantly, or HubSpot

---

## Setup

```bash
# Install dependencies
pip install groq requests beautifulsoup4

# Get a free Groq API key at https://console.groq.com
export GROQ_API_KEY=your_key_here
```

---

## Usage

```bash
# Run demo (no API key needed — shows pipeline with sample data)
python main.py

# Generate emails for 10 YC W24 companies (pain-led variant)
python main.py --live --batch W24 --limit 10 --variant pain

# Use insight-led email variant
python main.py --live --variant insight --limit 20

# Use founder-to-founder angle
python main.py --live --variant founder --limit 15

# Preview only (no CSV saved)
python main.py --preview-only
```

---

## Email Variants

| Variant | Approach | Best for |
|---------|----------|----------|
| `pain` | Opens with company-specific pain point | Series A–B, scaling teams |
| `insight` | Opens with industry insight, then connects | Founders who read a lot |
| `founder` | Founder-to-founder tone, acknowledges their build | Early stage / Seed |

---

## Output CSV Columns

| Column | Description |
|--------|-------------|
| `first_name` | Founder's first name (for personalization tokens) |
| `company_name` | Company name |
| `website` | Company website |
| `email_subject` | AI-generated subject line |
| `email_body` | Full personalized email body |
| `personalization_hook` | What specific detail was used to personalize |
| `variant` | Which email strategy was used |
| `founder_full_name` | Full founder name |

---

## Switching to Claude API (Production)

Replace the Groq client in `personalizer.py` with Anthropic's:

```python
# Replace:
from groq import Groq
client = Groq(api_key=GROQ_API_KEY)

# With:
import anthropic
client = anthropic.Anthropic(api_key=CLAUDE_API_KEY)

# And update the completion call:
response = client.messages.create(
    model="claude-sonnet-4-20250514",
    max_tokens=500,
    messages=[{"role": "user", "content": prompt}]
)
raw = response.content[0].text
```

---

## Extending This Pipeline

- **Add Apollo enrichment** — find verified emails for each founder
- **Add LinkedIn scraping** — pull recent posts for deeper personalization
- **Add HubSpot sync** — auto-create contacts + sequences via HubSpot API
- **Add A/B tracking** — track reply rates per variant, auto-optimize
- **Add Clay integration** — push enriched rows directly into Clay tables

---

## Stack

- Python 3.10+
- [Groq API](https://console.groq.com) (free, fast LLM inference)
- [YC API / Algolia](https://www.ycombinator.com/companies) (public company data)
- [Smartlead](https://smartlead.ai) / [Instantly](https://instantly.ai) (outbound sending)

---

*Built to demonstrate GTM engineering skills: scraping, enrichment, AI personalization, and outbound automation.*
