# SpendWise – Smart Personal Finance Manager

SpendWise is a clean, responsive personal finance dashboard for tracking income and expenses, setting monthly budgets, and understanding spending patterns. It is an open-source starter project built with Python, Flask, SQLite, and vanilla JavaScript.

> **Current scope:** This repository provides a working local MVP. It does not connect to banks, provide financial advice, or include multi-user authentication. Data is stored in a local SQLite database.

## Features

- Dashboard showing monthly income, expenses, balance, and remaining budget.
- Add income and expense transactions with categories, dates, and notes.
- Delete transactions.
- Filter transactions by type and month.
- Set or update a monthly spending budget.
- Visual six-month income/expense trend and category breakdown.
- INR currency formatting.
- Responsive layout for desktop, tablet, and mobile.
- SQLite database is created automatically and seeded with sample data on first run.

## Preview

Run the app locally and capture a screenshot of the dashboard to add it here. Example:

```md
![SpendWise dashboard](docs/screenshots/dashboard.png)
```

## Tech stack

- **Backend:** Python 3.10+, Flask
- **Database:** SQLite
- **Frontend:** HTML, CSS, JavaScript
- **Charts:** Chart.js (loaded from jsDelivr CDN)

## Requirements

- Python 3.10 or newer
- pip
- Internet access on first page load for Google Fonts and Chart.js CDN assets (the app's backend and core transaction features run locally)

## Run locally

### 1. Clone the repository

```bash
git clone https://github.com/YOUR_USERNAME/spendwise.git
cd spendwise
```

### 2. Create and activate a virtual environment

**Linux / macOS**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

**Windows PowerShell**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Start the application

```bash
python app.py
```

Open **http://127.0.0.1:5000** in your browser.

The `spendwise.db` SQLite database is created in the project directory on first launch. Sample transactions and a starter budget are inserted only when the transaction table is empty.

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/summary?month=YYYY-MM` | Monthly totals, budget, category totals, and trend |
| GET | `/api/transactions?month=YYYY-MM&kind=expense` | List transactions; month and kind are optional |
| POST | `/api/transactions` | Create a transaction |
| DELETE | `/api/transactions/<id>` | Delete a transaction |
| PUT | `/api/budget` | Create or update a monthly budget |
| GET | `/api/categories` | List supported income and expense categories |

### Create transaction example

```bash
curl -X POST http://127.0.0.1:5000/api/transactions \
  -H "Content-Type: application/json" \
  -d '{"kind":"expense","title":"Coffee","category":"Food & Dining","amount":180,"transaction_date":"2026-12-20","note":"Cafe"}'
```

### Set budget example

```bash
curl -X PUT http://127.0.0.1:5000/api/budget \
  -H "Content-Type: application/json" \
  -d '{"month":"2026-12","amount":25000}'
```

## Project structure

```text
spendwise/
├── app.py                 # Flask application and JSON API
├── requirements.txt       # Python dependencies
├── templates/
│   └── index.html         # Dashboard and modal markup
├── static/
│   ├── app.js             # Frontend logic and charts
│   └── style.css          # Responsive styling
├── .gitignore
├── LICENSE
└── README.md
```

## Data and privacy

All transaction data is stored in `spendwise.db` on the machine running the app. The database is excluded from Git by `.gitignore`. Do not commit personal financial data. This starter app has no authentication and should not be exposed publicly as-is. Before deploying it for real users, add authentication, authorization, CSRF protection, secure configuration, HTTPS, backups, and production-grade database hosting.

## Roadmap

- [ ] User accounts and secure authentication
- [ ] Edit existing transactions
- [ ] CSV import and export
- [ ] Recurring transactions and subscription reminders
- [ ] Receipt scanning with OCR
- [ ] Savings goals
- [ ] Optional AI-powered spending summaries with clear privacy controls
- [ ] Automated tests and CI workflow
- [ ] Docker deployment setup

## Contributing

Issues and pull requests are welcome. For substantial changes, open an issue first to discuss the proposal. Keep changes focused and include tests where practical.

## License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

##Live link
https://spendwise-rtsj.onrender.com
