import os
from dotenv import load_dotenv

load_dotenv()

OCEAN_API_KEY     = os.getenv("OCEAN_API_KEY")
PROSPEO_API_KEY   = os.getenv("PROSPEO_API_KEY")
EAZYREACH_API_KEY = os.getenv("EAZYREACH_API_KEY")
BREVO_API_KEY     = os.getenv("BREVO_API_KEY")

SENDER_EMAIL = os.getenv("SENDER_EMAIL", "veerareddy@rivoka.in")
SENDER_NAME  = os.getenv("SENDER_NAME", "Veerareddy S")

def validate_config():
    missing = []
    for name, val in [
        ("OCEAN_API_KEY",     OCEAN_API_KEY),
        ("PROSPEO_API_KEY",   PROSPEO_API_KEY),
        ("BREVO_API_KEY",     BREVO_API_KEY),
    ]:
        if not val or val.startswith("your_"):
            missing.append(name)
    if missing:
        raise EnvironmentError(
            f"Missing or placeholder API keys in .env: {', '.join(missing)}\n"
            "Please copy .env.example to .env and fill in your real keys."
        )

    # Warn if Eazyreach key is missing/placeholder
    if not EAZYREACH_API_KEY or EAZYREACH_API_KEY.startswith("your_") or EAZYREACH_API_KEY == "mock_key":
        print("\n  [!] EAZYREACH_API_KEY is placeholder or missing. Running Stage 3 in MOCK mode.")

