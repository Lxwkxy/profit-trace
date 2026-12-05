import sqlite3
from contextlib import closing

from flask import Flask, render_template_string

from import_data import DATABASE_FILE

app = Flask(__name__)


@app.get("/")
def home():
    with closing(sqlite3.connect(DATABASE_FILE)) as db:
        row = db.execute(
            "SELECT value, source_url, source_page FROM financial_values "
            "WHERE ticker = ? AND period_end = ? AND metric = ?",
            ("PTT", "2022-12-31", "sales_revenue"),
        ).fetchone()

    value, source_url, source_page = row

    return render_template_string(
    """
    <h1>PTT 2022 sales revenue</h1>
    <p>{{ amount }} baht</p>
    <p><a href="{{ source_url }}">View financial statement (page {{ source_page }})</a></p>
    """,
    amount=f"{value:,}",
    source_url=source_url,
    source_page=source_page,
)