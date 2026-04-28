"""
YC Company Scraper
Scrapes Y Combinator company directory for ICP targeting.
Target: B2B SaaS companies, Series A-C
"""

import requests
from bs4 import BeautifulSoup
import json
import time
import random

def scrape_yc_companies(batch: str = "W24", limit: int = 50) -> list[dict]:
    """
    Scrape YC company directory via their public API.
    Returns list of companies with name, description, website, batch.
    """
    print(f"🔍 Scraping YC companies from batch {batch}...")

    url = "https://api.ycombinator.com/v0.1/companies"
    params = {
        "batch": batch,
        "tags": "B2B",
        "page": 1
    }

    companies = []

    try:
        # YC has a public Algolia-powered search endpoint
        algolia_url = "https://45bwzj1sgc-dsn.algolia.net/1/indexes/*/queries"
        headers = {
            "x-algolia-application-id": "45BWZJ1SGC",
            "x-algolia-api-key": "Zjk5ZmM1OTRlNjAzMzA1YzViZGEwYzJhNDI3ODY3YjY5ZWFjYWIzNzYxYmJmNmZiYTY0NTkxNjdiYzNkMWI1N2ZpbHRlcnM9JTI4cHVibGljJTNEdHJ1ZSUyOQ==",
            "Content-Type": "application/json"
        }

        query = {
            "requests": [
                {
                    "indexName": "YCCompany_production",
                    "params": f"query=&hitsPerPage={limit}&page=0&filters=batch:{batch} AND tags:B2B"
                }
            ]
        }

        response = requests.post(algolia_url, headers=headers, json=query, timeout=10)

        if response.status_code == 200:
            data = response.json()
            hits = data.get("results", [{}])[0].get("hits", [])

            for hit in hits:
                company = {
                    "name": hit.get("name", ""),
                    "description": hit.get("one_liner", ""),
                    "long_description": hit.get("long_description", ""),
                    "website": hit.get("website", ""),
                    "batch": hit.get("batch", ""),
                    "founders": [f.get("full_name", "") for f in hit.get("founders", [])],
                    "founder_emails": [],  # enriched separately
                    "tags": hit.get("tags", []),
                    "stage": hit.get("stage", ""),
                    "team_size": hit.get("team_size", 0),
                    "location": hit.get("location", ""),
                }

                # Filter: only keep B2B SaaS companies with actual descriptions
                if company["name"] and company["description"]:
                    companies.append(company)

            print(f"✅ Found {len(companies)} B2B companies from YC {batch}")
        else:
            print(f"⚠️  API returned {response.status_code}, using fallback sample data")
            companies = get_sample_companies()

    except Exception as e:
        print(f"⚠️  Scraping error: {e}. Using sample data for demo.")
        companies = get_sample_companies()

    return companies[:limit]


def get_sample_companies() -> list[dict]:
    """
    Sample ICP companies for demo/testing purposes.
    In production, replace with real scrape or Apollo/Clay data.
    """
    return [
        {
            "name": "Draft AI",
            "description": "AI-powered proposal automation for B2B sales teams",
            "long_description": "Draft AI helps enterprise sales teams auto-generate RFP responses and proposals using AI, cutting proposal time from days to minutes.",
            "website": "https://draftai.com",
            "batch": "W24",
            "founders": ["Sarah Chen", "Marcus Williams"],
            "founder_emails": ["sarah@draftai.com"],
            "tags": ["B2B", "SaaS", "AI", "Sales"],
            "stage": "Series A",
            "team_size": 18,
            "location": "San Francisco, CA"
        },
        {
            "name": "FlowMetrics",
            "description": "Revenue attribution and pipeline analytics for B2B SaaS",
            "long_description": "FlowMetrics connects CRM, marketing automation, and product usage data to give revenue teams a single source of truth for pipeline health.",
            "website": "https://flowmetrics.io",
            "batch": "S23",
            "founders": ["Priya Sharma", "Daniel Park"],
            "founder_emails": ["priya@flowmetrics.io"],
            "tags": ["B2B", "SaaS", "Analytics", "Revenue Operations"],
            "stage": "Series A",
            "team_size": 22,
            "location": "New York, NY"
        },
        {
            "name": "NurtureIQ",
            "description": "AI-driven lead nurturing and scoring for demand gen teams",
            "long_description": "NurtureIQ uses behavioral signals and AI to automatically score, segment, and nurture leads — reducing MQL-to-SQL time by 60%.",
            "website": "https://nurtureiq.com",
            "batch": "W24",
            "founders": ["James O'Brien", "Anika Gupta"],
            "founder_emails": ["james@nurtureiq.com"],
            "tags": ["B2B", "SaaS", "Marketing", "Lead Generation"],
            "stage": "Seed",
            "team_size": 9,
            "location": "Austin, TX"
        },
        {
            "name": "StackAlign",
            "description": "Vendor consolidation and SaaS spend management platform",
            "long_description": "StackAlign helps IT and finance teams track, optimize, and consolidate their SaaS stack — average customer saves $200K/year.",
            "website": "https://stackalign.com",
            "batch": "S24",
            "founders": ["Leo Zhang"],
            "founder_emails": ["leo@stackalign.com"],
            "tags": ["B2B", "SaaS", "Finance", "IT Operations"],
            "stage": "Series A",
            "team_size": 31,
            "location": "Chicago, IL"
        },
        {
            "name": "Routeflow",
            "description": "Intelligent lead routing and rep assignment for RevOps teams",
            "long_description": "Routeflow auto-routes inbound leads to the right rep using territory, product fit, and availability signals — reducing response time from hours to minutes.",
            "website": "https://routeflow.io",
            "batch": "W23",
            "founders": ["Fatima Al-Hassan", "Ryan Torres"],
            "founder_emails": ["fatima@routeflow.io"],
            "tags": ["B2B", "SaaS", "Sales", "Revenue Operations"],
            "stage": "Series B",
            "team_size": 47,
            "location": "San Francisco, CA"
        }
    ]
