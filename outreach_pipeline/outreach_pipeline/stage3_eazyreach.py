"""
Stage 3 — Eazyreach
Input : list of contact dicts with linkedin_url
Output: same list, each dict enriched with verified "email" field
"""

import time
import requests
from config import EAZYREACH_API_KEY


EAZYREACH_BASE_URL = "https://api.eazyreach.app/v1"


def resolve_emails(contacts: list[dict]) -> list[dict]:
    """
    For each contact that has a LinkedIn URL, resolve their verified work email.
    Contacts without a LinkedIn URL or without a resolved email are skipped.
    Returns only contacts that have a verified email.
    """
    print(f"\n[Stage 3] Eazyreach — Resolving emails for {len(contacts)} contacts")

    # Check if we should use mock mode
    is_mock = not EAZYREACH_API_KEY or EAZYREACH_API_KEY.startswith("your_") or EAZYREACH_API_KEY == "mock_key"
    if is_mock:
        print("  [!] Running in MOCK mode — generating dummy emails.")

    headers = {
        "Authorization": f"Bearer {EAZYREACH_API_KEY}",
        "Content-Type": "application/json",
    }

    enriched = []

    for contact in contacts:
        linkedin_url = contact.get("linkedin_url", "").strip()
        if not linkedin_url:
            print(f"  [~] Skipping {contact.get('name', 'Unknown')} — no LinkedIn URL")
            continue

        print(f"  → Resolving: {contact.get('name')} ({linkedin_url})")

        if is_mock:
            name_parts = contact.get("name", "contact").lower().split()
            first = name_parts[0] if name_parts else "contact"
            last = name_parts[-1] if len(name_parts) > 1 else ""
            domain = contact.get("domain", "example.com")
            email = f"{first}.{last}@{domain}" if last else f"{first}@{domain}"
            contact["email"] = email
            enriched.append(contact)
            print(f"      ✓ {email} (MOCKED)")
            time.sleep(0.1)
            continue

        try:
            response = requests.post(
                f"{EAZYREACH_BASE_URL}/find-email",
                json={"linkedin_url": linkedin_url},
                headers=headers,
                timeout=30,
            )
            response.raise_for_status()
            data = response.json()

            email = (
                data.get("email")
                or data.get("work_email")
                or data.get("data", {}).get("email")
                or ""
            )

            if email:
                contact["email"] = email
                enriched.append(contact)
                print(f"      ✓ {email}")
            else:
                print(f"      [~] No email resolved for {contact.get('name')}")

            time.sleep(0.5)

        except requests.exceptions.HTTPError as e:
            print(f"      [✗] Eazyreach error: {e.response.status_code} — {e.response.text}")
        except requests.exceptions.RequestException as e:
            print(f"      [✗] Network error: {e}")

    print(f"\n  [✓] Emails resolved: {len(enriched)} / {len(contacts)}")
    return enriched
