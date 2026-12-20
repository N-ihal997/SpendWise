from datetime import date, datetime
from pathlib import Path
import sqlite3

from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "spendwise.db"
app = Flask(__name__)

CATEGORIES = {
    "expense": ["Food & Dining", "Transport", "Shopping", "Bills & Utilities", "Entertainment", "Health", "Education", "Other"],
    "income": ["Salary", "Freelance", "Business", "Investment", "Other"],
}


def get_db():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db():
    with get_db() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL CHECK(kind IN ('income','expense')),
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            amount REAL NOT NULL CHECK(amount > 0),
            transaction_date TEXT NOT NULL,
            note TEXT DEFAULT ''
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS budgets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            month TEXT NOT NULL UNIQUE,
            amount REAL NOT NULL CHECK(amount >= 0)
        )""")
        count = db.execute("SELECT COUNT(*) FROM transactions").fetchone()[0]
        if count == 0:
            samples = [
                ("income", "Monthly salary", "Salary", 52000, date.today().replace(day=1).isoformat(), "Main income"),
                ("expense", "Groceries", "Food & Dining", 2450, date.today().isoformat(), "Weekly groceries"),
                ("expense", "Cab ride", "Transport", 420, date.today().isoformat(), "Office commute"),
                ("expense", "Internet bill", "Bills & Utilities", 899, date.today().isoformat(), "Monthly connection"),
            ]
            db.executemany("INSERT INTO transactions(kind,title,category,amount,transaction_date,note) VALUES(?,?,?,?,?,?)", samples)
            db.execute("INSERT OR IGNORE INTO budgets(month, amount) VALUES(?, ?)", (date.today().strftime("%Y-%m"), 20000))


def valid_transaction(data):
    kind = str(data.get("kind", "")).lower()
    title = str(data.get("title", "")).strip()
    category = str(data.get("category", "")).strip()
    try:
        amount = float(data.get("amount", 0))
    except (TypeError, ValueError):
        amount = 0
    transaction_date = str(data.get("transaction_date", ""))
    try:
        datetime.strptime(transaction_date, "%Y-%m-%d")
    except ValueError:
        return None, "Enter a valid transaction date."
    if kind not in CATEGORIES:
        return None, "Choose income or expense."
    if not title or len(title) > 80:
        return None, "Title is required (maximum 80 characters)."
    if category not in CATEGORIES[kind]:
        return None, "Choose a valid category."
    if amount <= 0 or amount > 100000000:
        return None, "Amount must be greater than zero."
    return {"kind": kind, "title": title, "category": category, "amount": amount,
            "transaction_date": transaction_date, "note": str(data.get("note", "")).strip()[:250]}, None


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/api/summary")
def summary():
    month = request.args.get("month", date.today().strftime("%Y-%m"))
    with get_db() as db:
        rows = db.execute("SELECT kind, COALESCE(SUM(amount),0) total FROM transactions WHERE substr(transaction_date,1,7)=? GROUP BY kind", (month,)).fetchall()
        totals = {row["kind"]: row["total"] for row in rows}
        budget_row = db.execute("SELECT amount FROM budgets WHERE month=?", (month,)).fetchone()
        expenses = db.execute("SELECT category, SUM(amount) total FROM transactions WHERE kind='expense' AND substr(transaction_date,1,7)=? GROUP BY category ORDER BY total DESC", (month,)).fetchall()
        trend = db.execute("SELECT substr(transaction_date,1,7) month, SUM(CASE WHEN kind='income' THEN amount ELSE 0 END) income, SUM(CASE WHEN kind='expense' THEN amount ELSE 0 END) expenses FROM transactions WHERE transaction_date >= date('now','start of month','-5 months') GROUP BY substr(transaction_date,1,7) ORDER BY month", ()).fetchall()
    income, spent = totals.get("income", 0), totals.get("expense", 0)
    budget = budget_row["amount"] if budget_row else 20000
    return jsonify({"month": month, "income": income, "expenses": spent, "balance": income-spent,
                    "budget": budget, "remaining": budget-spent,
                    "categories": [dict(r) for r in expenses], "trend": [dict(r) for r in trend]})


@app.get("/api/transactions")
def transactions():
    month = request.args.get("month")
    kind = request.args.get("kind")
    query = "SELECT * FROM transactions WHERE 1=1"
    params = []
    if month:
        query += " AND substr(transaction_date,1,7)=?"; params.append(month)
    if kind in ("income", "expense"):
        query += " AND kind=?"; params.append(kind)
    query += " ORDER BY transaction_date DESC, id DESC LIMIT 200"
    with get_db() as db:
        rows = db.execute(query, params).fetchall()
    return jsonify([dict(row) for row in rows])


@app.post("/api/transactions")
def add_transaction():
    data, error = valid_transaction(request.get_json(silent=True) or {})
    if error:
        return jsonify({"error": error}), 400
    with get_db() as db:
        cursor = db.execute("INSERT INTO transactions(kind,title,category,amount,transaction_date,note) VALUES(:kind,:title,:category,:amount,:transaction_date,:note)", data)
        row = db.execute("SELECT * FROM transactions WHERE id=?", (cursor.lastrowid,)).fetchone()
    return jsonify(dict(row)), 201


@app.delete("/api/transactions/<int:transaction_id>")
def delete_transaction(transaction_id):
    with get_db() as db:
        cursor = db.execute("DELETE FROM transactions WHERE id=?", (transaction_id,))
    if cursor.rowcount == 0:
        return jsonify({"error": "Transaction not found."}), 404
    return jsonify({"success": True})


@app.put("/api/budget")
def set_budget():
    data = request.get_json(silent=True) or {}
    month = str(data.get("month", ""))
    try:
        datetime.strptime(month, "%Y-%m")
        amount = float(data.get("amount", -1))
        if amount < 0 or amount > 100000000:
            raise ValueError
    except (ValueError, TypeError):
        return jsonify({"error": "Enter a valid month and non-negative budget."}), 400
    with get_db() as db:
        db.execute("INSERT INTO budgets(month,amount) VALUES(?,?) ON CONFLICT(month) DO UPDATE SET amount=excluded.amount", (month, amount))
    return jsonify({"month": month, "amount": amount})


@app.get("/api/categories")
def categories():
    return jsonify(CATEGORIES)


# Initialize the database both for local runs and production WSGI servers (Gunicorn).
init_db()

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(__import__("os").environ.get("PORT", 5000)), debug=False)
