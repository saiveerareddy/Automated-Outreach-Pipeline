"""
Stage 1 — Ocean.io
Input : seed company domain (e.g. "stripe.com")
Output: list of lookalike company domains
"""

import requests
from config import OCEAN_API_KEY


OCEAN_BASE_URL = "https://api.ocean.io/v3"


def find_lookalike_companies(seed_domain: str, limit: int = 10) -> list[str]:
    """
    Call Ocean.io Lookalike API with the seed domain.
    Returns a list of similar company domains.
    """
    print(f"\n[Stage 1] Ocean.io — Finding lookalike companies for: {seed_domain}")

    headers = {
        "X-Api-Token": OCEAN_API_KEY,
        "Content-Type": "application/json",
    }

    payload = {
        "size": limit,
        "fields": ["domain"],
        "companiesFilters": {
            "lookalikeDomains": [seed_domain]
        }
    }

    try:
        response = requests.post(
            f"{OCEAN_BASE_URL}/search/companies",
            json=payload,
            headers=headers,
            timeout=30,
        )
        response.raise_for_status()
        data = response.json()
        # Ocean.io returns results under "companies" or "results" key
        companies = data.get("companies") or data.get("results") or []
        domains = []
        for item in companies:
            # Check if company data is nested under a 'company' key or top-level
            company_data = item.get("company") if isinstance(item.get("company"), dict) else item
            domain = company_data.get("domain") or company_data.get("website") or item.get("domain") or item.get("website")
            if domain:
                # Strip protocol if present
                domain = domain.replace("https://", "").replace("http://", "").strip("/")
                domains.append(domain)

        if not domains:
            print(f"  [!] No lookalike companies found for {seed_domain}")
        else:
            print(f"  [✓] Found {len(domains)} lookalike companies:")
            for d in domains:
                print(f"      • {d}")

        return domains

    except requests.exceptions.HTTPError as e:
        print(f"  [✗] Ocean.io API error: {e.response.status_code} — {e.response.text}")
        return []
    except requests.exceptions.RequestException as e:
        print(f"  [✗] Network error calling Ocean.io: {e}")
        return []
