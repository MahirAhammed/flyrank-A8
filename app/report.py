"SELECT COUNT(*) FROM BOOKS"
"SELECT AVG(price) as avg_price FROM books"
"SELECT * FROM books ORDER BY price desc LIMIT 5"
"SELECT COUNT(*) as number FROM books GROUP BY rating"
from app.db import get_connection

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