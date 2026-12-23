"""A practice shop with one vulnerable and one safe page. Never put this on a network."""

import sqlite3

from flask import Flask, request

app = Flask(__name__)


def query(sql: str, values: tuple = ()) -> str:
    with sqlite3.connect(":memory:") as database:
        database.execute("CREATE TABLE products (id TEXT, name TEXT)")
        database.execute("INSERT INTO products VALUES ('1', 'Coffee'), ('2', 'Tea')")
        rows = database.execute(sql, values).fetchall()
    return ", ".join(name for (name,) in rows) or "No product found"


@app.get("/vulnerable")
def vulnerable():
    try:
        return query(f"SELECT name FROM products WHERE id = '{request.args.get('id', '')}'")
    except sqlite3.Error as error:
        return f"sqlite3.OperationalError: {error}", 500


@app.get("/safe")
def safe():
    return query("SELECT name FROM products WHERE id = ?", (request.args.get("id", ""),))


if __name__ == "__main__":
    app.run(port=5001)
