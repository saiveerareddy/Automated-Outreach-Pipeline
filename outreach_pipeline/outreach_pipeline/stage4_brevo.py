"""
Stage 4 — Brevo
Input : list of contacts with verified emails
Output: sends personalized outreach emails via Brevo API
"""

import requests
from config import BREVO_API_KEY, SENDER_EMAIL, SENDER_NAME


BREVO_BASE_URL = "https://api.brevo.com/v3"


def build_email_subject(contact: dict) -> str:
    first_name = contact.get("name", "").split()[0] if contact.get("name") else "there"
    return f"Quick question for {first_name} — partnership opportunity"


def build_email_body(contact: dict) -> str:
    first_name = contact.get("name", "").split()[0] if contact.get("name") else "there"
    title  = contact.get("title", "your role")
    domain = contact.get("domain", "your company")

    return f"""Hi {first_name},

I came across {domain} and was genuinely impressed by what your team is building.

As someone working in the outreach and automation space, I believe there could be a strong synergy between what we do and the goals you're likely driving as {title}.

I'd love to schedule a quick 15-minute call to explore whether there's a fit — no pitch, just a conversation.

Would you be open to connecting this week?

Best regards,
{SENDER_NAME}
{SENDER_EMAIL}
"""


def send_emails(contacts: list[dict], dry_run: bool = False) -> dict:
    """
    Send personalized outreach emails via Brevo transactional API.
    If dry_run=True, prints what would be sent without actually sending.
    Returns a summary dict.
    """
    print(f"\n[Stage 4] Brevo — Sending outreach emails to {len(contacts)} contacts")

    if dry_run:
        print("  [DRY RUN] No emails will actually be sent.\n")

    headers = {
        "api-key": BREVO_API_KEY,
        "Content-Type": "application/json",
    }

    results = {"sent": 0, "failed": 0, "skipped": 0}

    for contact in contacts:
        email   = contact.get("email", "").strip()
        name    = contact.get("name", "Contact")
        subject = build_email_subject(contact)
        body    = build_email_body(contact)

        if not email:
            print(f"  [~] Skipping {name} — no email address")
            results["skipped"] += 1
            continue

        if dry_run:
            print(f"  [DRY RUN] Would send to: {name} <{email}>")
            print(f"            Subject: {subject}")
            results["sent"] += 1
            continue

        payload = {
            "sender":      {"name": SENDER_NAME, "email": SENDER_EMAIL},
            "to":          [{"email": email, "name": name}],
            "subject":     subject,
            "textContent": body,
        }

        try:
            response = requests.post(
                f"{BREVO_BASE_URL}/smtp/email",
                json=payload,
                headers=headers,
                timeout=30,
            )
            response.raise_for_status()
            print(f"  [✓] Sent to {name} <{email}>")
            results["sent"] += 1

        except requests.exceptions.HTTPError as e:
            print(f"  [✗] Failed to send to {name}: {e.response.status_code} — {e.response.text}")
            results["failed"] += 1
        except requests.exceptions.RequestException as e:
            print(f"  [✗] Network error for {name}: {e}")
            results["failed"] += 1

    return results
