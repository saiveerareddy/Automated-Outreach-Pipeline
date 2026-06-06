"""
Stage 2 — Prospeo
Input : list of company domains
Output: list of dicts {name, title, linkedin_url, domain}
"""

import time
import requests
from config import PROSPEO_API_KEY


PROSPEO_BASE_URL = "https://api.prospeo.io"

# Titles we consider decision-makers
DECISION_MAKER_TITLES = [
    "CEO", "CTO", "COO", "CFO", "CMO", "CRO",
    "VP", "Vice President", "Director", "Head of",
    "Founder", "Co-Founder", "Partner", "President",
    "Managing Director", "General Manager",
]


def is_decision_maker(title: str) -> bool:
    if not title:
        return False
    title_upper = title.upper()
    return any(t.upper() in title_upper for t in DECISION_MAKER_TITLES)


def find_decision_makers(domains: list[str]) -> list[dict]:
    """
    For each domain, find C-suite / VP-level contacts with LinkedIn URLs.
    Returns a flat list of contact dicts.
    """
    print(f"\n[Stage 2] Prospeo — Finding decision-makers for {len(domains)} companies")

    headers = {
        "X-KEY": PROSPEO_API_KEY,
        "Content-Type": "application/json",
    }

    all_contacts = []

    for domain in domains:
        print(f"  → Searching: {domain}")
        payload = {
            "filters": {
                "person_search": {
                    "include": [domain]
                }
            }
        }
        try:
            response = requests.post(
                f"{PROSPEO_BASE_URL}/search-person",
                json=payload,
                headers=headers,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()

            results = data.get("results") or []

            for item in results:
                person = item.get("person") or {}
                title = person.get("current_job_title") or ""
                if not is_decision_maker(title):
                    continue

                linkedin = person.get("linkedin_url") or ""

                entry = {
                    "domain":       domain,
                    "name":         person.get("full_name") or f"{person.get('first_name', '')} {person.get('last_name', '')}".strip(),
                    "title":        title,
                    "linkedin_url": linkedin,
                }
                all_contacts.append(entry)
                print(f"      ✓ {entry['name']} — {title}")

            # Respect rate limits for search endpoint
            time.sleep(1.5)

        except requests.exceptions.HTTPError as e:
            # Check if it's just NO_RESULTS (HTTP 400 with NO_RESULTS error code)
            try:
                err_data = e.response.json()
                if err_data.get("error_code") == "NO_RESULTS":
                    print(f"      [~] No decision-makers found for {domain}")
                    continue
            except Exception:
                pass
            print(f"      [✗] Prospeo error for {domain}: {e.response.status_code} — {e.response.text}")
        except requests.exceptions.RequestException as e:
            print(f"      [✗] Network error for {domain}: {e}")

    print(f"\n  [✓] Total decision-makers found: {len(all_contacts)}")
    return all_contacts
