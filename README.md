# PDF Generator
A smiple FastAPI service that turns 60 scraped book records into a PDF report, served over HTTP. Pipeline followed: query -> render -> store -> download.

## Dataset
Uses `books.json`, 60 validated book records scraped from books.toscrape.com.

## How to run

```bash
pip install -r requirements.txt
playwright install chromium

python -m scripts.seed          # seeds report.db from books.json
uvicorn app.main:app --reload
```

## Aggregation SQL

```sql
-- Total number of books
SELECT COUNT(*) AS total FROM books;

-- Average price
SELECT ROUND(AVG(price), 2) AS avg_price FROM books;

-- Top 5 most expensive books
SELECT * FROM books ORDER BY price DESC LIMIT 5;

-- Number of books per star rating
SELECT rating, COUNT(*) AS count FROM books GROUP BY rating ORDER BY rating;
```

## POST -> download

\`\`\`bash
$ time curl -i -X POST http://127.0.0.1:8000/reports
HTTP/1.1 201 Created
{"id": 1, "file": "/reports/1/file"}
8.406s

$ curl -o my-report.pdf http://127.0.0.1:8000/reports/1/file
# Downloads 3 page PDF
$ file my-report.pdf 
my-report.pdf: PDF document, version 1.4, 3 page(s)
\`\`\`

## Stage 4: Request time
> Move the process to background job once report generation takes long enough that a user is left waiting more than a couple of seconds, or once multiple users can hit `POST /reports` concurrently.

## Stage 5: Duplicate Requests
> T ensure idempotency, this check protects against multiple requests for "Generate report", or a client retrying a slow request, from silently piling up duplicate files and rows. A real-world example: an e-commerce checkout that emails an order confirmation on every POST, without an idempotency check.

## Report sample
![Report page 1](report-demo.png)