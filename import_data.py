import csv
import sqlite3
from contextlib import closing

from compare import DATA_FILE


DATABASE_FILE = DATA_FILE.with_name("profit_trace.sqlite3")


def import_data(csv_path, database_path):
    documents = set()
    financial_values = []
    with csv_path.open(encoding="utf-8-sig", newline="") as source:
        for row in csv.DictReader(source):
            documents.add((row["source_url"],))
            financial_values.append((
                row["ticker"], row["period_start"], row["period_end"],
                row["statement_scope"], row["metric"], row["source_label"],
                int(row["value"]), row["unit"], row["source_url"], int(row["source_page"]),
            ))

    with closing(sqlite3.connect(database_path)) as db:
        db.execute("PRAGMA foreign_keys = ON")
        with db:
            db.execute("BEGIN")
            db.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    source_url TEXT NOT NULL PRIMARY KEY
                )
            """)
            db.execute("""
                CREATE TABLE IF NOT EXISTS financial_values (
                    ticker TEXT NOT NULL,
                    period_start TEXT NOT NULL,
                    period_end TEXT NOT NULL,
                    statement_scope TEXT NOT NULL,
                    metric TEXT NOT NULL,
                    source_label TEXT NOT NULL,
                    value INTEGER NOT NULL,
                    unit TEXT NOT NULL,
                    source_url TEXT NOT NULL REFERENCES documents(source_url),
                    source_page INTEGER NOT NULL CHECK (source_page > 0),
                    PRIMARY KEY (ticker, period_start, period_end, statement_scope, metric)
                )
            """)
            db.executemany("""
                INSERT INTO documents (source_url) VALUES (?)
                ON CONFLICT (source_url) DO NOTHING
            """, sorted(documents))
            db.executemany("""
                INSERT INTO financial_values (
                    ticker, period_start, period_end, statement_scope, metric,
                    source_label, value, unit, source_url, source_page
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT (ticker, period_start, period_end, statement_scope, metric)
                DO UPDATE SET source_label = excluded.source_label, value = excluded.value,
                    unit = excluded.unit, source_url = excluded.source_url,
                    source_page = excluded.source_page
            """, financial_values)

    return len(financial_values), len(documents)


if __name__ == "__main__":
    values_count, documents_count = import_data(DATA_FILE, DATABASE_FILE)
    print(f"Imported {values_count} financial values from {documents_count} documents.")
    print(DATABASE_FILE)
