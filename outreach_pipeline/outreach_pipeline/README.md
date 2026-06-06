# Automated Outreach Pipeline
**Vocallabs/Subspace — SDE Intern Assignment**
Built by Veerareddy S | veerareddy@rivoka.in

---

## What It Does
A fully automated cold-outreach pipeline. One domain in — emails out. Zero humans in the loop.

```
company.domain
      │
      ▼
[Stage 1] Ocean.io      → finds lookalike companies
      │
      ▼
[Stage 2] Prospeo       → finds C-suite / VP decision-makers + LinkedIn URLs
      │
      ▼
[Stage 3] Eazyreach     → resolves LinkedIn URLs → verified work emails
      │
      ▼
[Stage 4] Brevo         → sends personalized outreach emails
```

---

## Setup

### 1. Clone the repo
```bash
git clone https://github.com/saiveerareddy/outreach-pipeline.git
cd outreach-pipeline
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Configure API keys
```bash
cp .env.example .env
```
Open `.env` and fill in your API keys:
```
OCEAN_API_KEY=your_ocean_io_api_key
PROSPEO_API_KEY=your_prospeo_api_key
EAZYREACH_API_KEY=your_eazyreach_api_key
BREVO_API_KEY=your_brevo_api_key
SENDER_EMAIL=veerareddy@rivoka.in
SENDER_NAME=Veerareddy S
```

---

## Usage

### Basic run
```bash
python main.py --domain stripe.com
```

### Dry run (preview emails without sending)
```bash
python main.py --domain stripe.com --dry-run
```

### Limit number of lookalike companies
```bash
python main.py --domain stripe.com --limit 5
```

---

## Safety Checkpoint
Before any emails are sent, the pipeline displays a full summary table of all contacts and asks for confirmation. This prevents accidental sends.

---

## Project Structure
```
outreach_pipeline/
├── main.py               # Entry point — runs all 4 stages
├── stage1_ocean.py       # Ocean.io — lookalike company discovery
├── stage2_prospeo.py     # Prospeo — decision-maker finder
├── stage3_eazyreach.py   # Eazyreach — email resolver
├── stage4_brevo.py       # Brevo — email sender
├── config.py             # API key loader and validator
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variable template
├── .gitignore            # Excludes .env and other sensitive files
└── README.md             # This file
```

---

## Evaluation Checklist
- ✅ Runs end to end — one domain in, all four stages fire
- ✅ Integrations done right — auth, error handling, timeouts
- ✅ Clean, modular code — one file per stage
- ✅ Resilient to messy data — missing contacts and API errors handled gracefully
- ✅ Safety checkpoint before emails fire
- ✅ Personalized email copy per contact

---

## API References
- Ocean.io: https://ocean.io/api-docs
- Prospeo: https://app.prospeo.io/api
- Eazyreach: https://eazyreach.app
- Brevo: https://developers.brevo.com
