import json
from pathlib import Path
from app.db import init_db, get_connection

BOOKS_JSON = Path(__file__).resolve().parent.parent / "books.json"
RATINGS = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5,}

def seed_records():
    init_db()
    con = get_connection()
    cur = con.cursor()

    cur.execute("DELETE FROM books")

    with open(BOOKS_JSON, encoding= "utf-8") as f:
        books = json.load(f)

    rows = [
            (
                book["title"], 
                book["price_gbp"], 
                RATINGS.get(book["rating_text"], 0),
                book["product_url"]
            ) 
            for book in books
        ]

    cur.executemany("INSERT INTO books (title, price, rating, url) VALUES (?, ?, ?, ?)", rows)
    con.commit()

    count = cur.execute("SELECT COUNT(*) FROM books").fetchone()[0]
    con.close()

    print(f"Seeded books: {count}")

if __name__ == "__main__":
    seed_records()