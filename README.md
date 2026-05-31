# TraderLog 📈

A professional trading journal and analytics system built with Streamlit.
Manage trades, daily journals, screenshots, and get automated mistake analysis.

## Quick Start

### 1. Install `uv` (if not already installed)

```bash
# macOS / Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows (PowerShell)
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Enter the project folder

```bash
cd traderlog
```

### 3. Run — one command, zero setup

```bash
uv run streamlit run traderlog/app.py
```

`uv` auto-creates a virtualenv and installs all deps on first run.

---

## Features

| Page | What it does |
|------|-------------|
| Dashboard | Equity curve, KPIs, charts, live mistake alerts |
| Log Trade | Full trade entry + multi-screenshot upload |
| Daily Journal | Market summary, mindset, tomorrow's plan |
| Mistake Analysis | Automated pattern detection — emotions, setups, days |
| Insights Library | Your personal edge playbook with confidence rating |
| Trade History | Filterable ledger, screenshot gallery, CSV export |

## Data Storage

```
~/.traderlog/
├── data.json        # All trades, journals, insights
└── screenshots/     # Trade chart images
```

No cloud. No account. Your data stays on your machine.

## Project Structure

```
traderlog/
├── pyproject.toml
├── README.md
└── traderlog/
    ├── app.py          # UI & pages
    ├── data.py         # Persistence
    ├── analytics.py    # Plotly charts & mistake detection
    └── theme.py        # CSS
```
