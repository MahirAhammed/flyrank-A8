from datetime import datetime, date
from pathlib import Path

from app.db import get_connection
from app.render import build_html, render_pdf

REPORTS_DIR = Path(__file__).resolve().parent.parent / "reports"

def get_report_data():
    con = get_connection()
    cur = con.cursor()

    # Total number of books
    cur.execute("SELECT COUNT(*) AS total FROM books")
    total_books = cur.fetchone()["total"]

    # Average price
    cur.execute("SELECT ROUND(AVG(price), 2) AS avg_price FROM books")
    average_price = cur.fetchone()["avg_price"]

    # Top 5 most expensive books
    cur.execute("""SELECT * FROM books ORDER BY price DESC LIMIT 5""")
    expensives_books = [dict(row) for row in cur.fetchall()]

    # Number of books per star rating
    cur.execute("""
        SELECT rating, COUNT(*) AS count
        FROM books
        GROUP BY rating
        ORDER BY rating
    """)
    books_per_rating = [dict(row) for row in cur.fetchall()]

    con.close()

    return {
        "total_books": total_books,
        "average_price": average_price,
        "expensive_books": expensives_books,
        "books_per_rating": books_per_rating,
    }


def get_all_books():
    con = get_connection()
    cur = con.cursor()
    cur.execute("SELECT title, price, rating, url FROM books ORDER BY id")
    rows = [dict(row) for row in cur.fetchall()]
    cur.close()
    return rows


def generate_report(force: bool = False) -> dict:
    """Runs the full pipeline: query -> render -> save -> record."""

    if not force:
        report_today = get_daily_report()
        if report_today:
            return {**report_today, "is_new": False}
        
    con = get_connection()
    cur = con.cursor()

    report_data = get_report_data()
    all_books = get_all_books()
    html = build_html(report_data, all_books)

    created_at = datetime.now().isoformat()

    cur.execute(
        "INSERT INTO reports (path, created_at) VALUES (?, ?)",
        ("", created_at),
    )
    report_id = cur.lastrowid

    output_path = REPORTS_DIR / f"{report_id}.pdf"
    render_pdf(html, str(output_path))

    cur.execute(
        "UPDATE reports SET path = ? WHERE id = ?",
        (str(output_path), report_id),
    )
    con.commit()
    con.close()

    return {"id": report_id, "path": str(output_path), "created_at": created_at, "is_new": True}


def get_report_by_id(report_id: int) -> dict | None:
    con = get_connection()
    cur = con.cursor()
    cur.execute("SELECT * FROM reports WHERE id = ?", (report_id,))
    row = cur.fetchone()
    con.close()
    return dict(row) if row else None


def get_daily_report() -> dict | None:
    """Returns today's report row if one exists, else None."""
    con = get_connection()
    cur = con.cursor()
    today = date.today().isoformat()
    cur.execute(
        "SELECT * FROM reports WHERE date(created_at) = ? ORDER BY id DESC LIMIT 1",
        (today,),
    )
    row = cur.fetchone()
    con.close()
    return dict(row) if row else None