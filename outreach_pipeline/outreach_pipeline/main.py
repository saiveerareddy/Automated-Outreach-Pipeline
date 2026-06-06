#!/usr/bin/env python3
"""
Automated Outreach Pipeline — Vocallabs/Subspace Assignment
Author : Veerareddy S | veerareddy@rivoka.in

Usage:
    python main.py --domain stripe.com
    python main.py --domain stripe.com --dry-run   # preview without sending emails
    python main.py --domain stripe.com --limit 5   # limit lookalike companies
"""

import argparse
import sys

from colorama import init, Fore, Style

from config import validate_config
from stage1_ocean    import find_lookalike_companies
from stage2_prospeo  import find_decision_makers
from stage3_eazyreach import resolve_emails
from stage4_brevo    import send_emails

init(autoreset=True)  # colorama


def print_banner():
    print(Fore.CYAN + Style.BRIGHT + """
╔══════════════════════════════════════════════════════╗
║       Automated Outreach Pipeline — Vocallabs        ║
║       One domain in. Emails out. Zero humans.        ║
╚══════════════════════════════════════════════════════╝
""")


def print_summary(contacts: list[dict]):
    """Print a summary table before emails fire — safety checkpoint."""
    print(Fore.YELLOW + Style.BRIGHT + "\n" + "="*54)
    print(Fore.YELLOW + Style.BRIGHT + "  SAFETY CHECKPOINT — Review before sending")
    print(Fore.YELLOW + Style.BRIGHT + "="*54)
    print(f"  {'NAME':<25} {'TITLE':<25} {'EMAIL'}")
    print("  " + "-"*80)
    for c in contacts:
        print(f"  {c.get('name',''):<25} {c.get('title',''):<25} {c.get('email','')}")
    print(Fore.YELLOW + Style.BRIGHT + "="*54)
    print(f"\n  Total emails ready to send: {len(contacts)}\n")


def confirm_send() -> bool:
    answer = input(Fore.GREEN + "  Proceed and send all emails? [yes/no]: ").strip().lower()
    return answer in ("yes", "y")


def main():
    # Force UTF-8 stdout encoding on Windows to prevent UnicodeEncodeError with box-drawing characters
    if sys.platform == "win32":
        try:
            sys.stdout.reconfigure(encoding='utf-8')
        except AttributeError:
            pass

    print_banner()

    parser = argparse.ArgumentParser(description="Automated cold-outreach pipeline")
    parser.add_argument("--domain",  required=True, help="Seed company domain, e.g. stripe.com")
    parser.add_argument("--limit",   type=int, default=10, help="Max lookalike companies (default: 10)")
    parser.add_argument("--dry-run", action="store_true", help="Preview emails without sending")
    args = parser.parse_args()

    # ── Validate API keys ──────────────────────────────────────────────────
    try:
        validate_config()
    except EnvironmentError as e:
        print(Fore.RED + f"\n[ERROR] {e}")
        sys.exit(1)

    seed_domain = args.domain.replace("https://", "").replace("http://", "").strip("/")
    print(f"\n  Seed domain : {Fore.CYAN}{seed_domain}")
    print(f"  Limit       : {args.limit} lookalike companies")
    print(f"  Mode        : {'DRY RUN (no emails sent)' if args.dry_run else 'LIVE'}\n")

    # ── Stage 1: Ocean.io ──────────────────────────────────────────────────
    domains = find_lookalike_companies(seed_domain, limit=args.limit)
    if not domains:
        print(Fore.RED + "\n[Pipeline stopped] No lookalike companies found. Check your Ocean.io API key or try a different domain.")
        sys.exit(0)

    # ── Stage 2: Prospeo ───────────────────────────────────────────────────
    contacts = find_decision_makers(domains)
    if not contacts:
        print(Fore.RED + "\n[Pipeline stopped] No decision-makers found.")
        sys.exit(0)

    # ── Stage 3: Eazyreach ─────────────────────────────────────────────────
    enriched = resolve_emails(contacts)
    if not enriched:
        print(Fore.RED + "\n[Pipeline stopped] Could not resolve any emails.")
        sys.exit(0)

    # ── Safety Checkpoint ──────────────────────────────────────────────────
    print_summary(enriched)

    if args.dry_run:
        print(Fore.YELLOW + "  DRY RUN mode — skipping send confirmation.\n")
        send_emails(enriched, dry_run=True)
    else:
        if not confirm_send():
            print(Fore.YELLOW + "\n  Aborted by user. No emails were sent.")
            sys.exit(0)
        # ── Stage 4: Brevo ─────────────────────────────────────────────────
        results = send_emails(enriched, dry_run=False)
        print(Fore.GREEN + Style.BRIGHT + f"""
╔══════════════════════════════════════╗
║           Pipeline Complete          ║
╠══════════════════════════════════════╣
║  Emails sent    : {results['sent']:<4}                 ║
║  Emails failed  : {results['failed']:<4}                 ║
║  Contacts skipped: {results['skipped']:<3}                 ║
╚══════════════════════════════════════╝
""")


if __name__ == "__main__":
    main()
