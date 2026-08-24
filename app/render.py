from datetime import date
from playwright.sync_api import sync_playwright

def build_html(report_data: dict, all_books: list) -> str:
    today = date.today().isoformat()

    expensives_books = "".join(
        f"""
        <tr>
            <td>{b['title']}</td>
            <td>£{b['price']:.2f}</td>
            <td>{b['rating']}</td>
        </tr>
        """
        for b in report_data["expensive_books"]
    )

    all_books_rows = "".join(
        f"""
        <tr>
            <td>{b['title']}</td>
            <td>£{b['price']:.2f}</td>
            <td>{b['rating']}</td>
        </tr>
        """
        for b in all_books
    )

    return f"""
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="utf-8" />
        <title>Report-{today}</title>
        <style>
            body {{
                font-family: Georgia, serif;
                color: #1a1a1a;
                margin: 40px;
                line-height: 1.4;
            }}

            h1 {{
                font-size: 24px;
                margin: 0;
                border-bottom: 2px solid #1a1a1a;
                padding-bottom: 8px;
            }}

            .subtitle {{
                color: #777;
                font-size: 13px;
                margin: 6px 0 28px 0;
            }}

            .totals {{
                margin-bottom: 32px;
            }}

            .totals span {{
                display: inline-block;
                margin-right: 40px;
                font-size: 13px;
                color: #555;
            }}

            .totals strong {{
                display: block;
                font-size: 22px;
                color: #1a1a1a;
                font-weight: normal;
            }}

            h2 {{
                font-size: 14px;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: #555;
                margin-top: 32px;
                margin-bottom: 10px;
                border-bottom: 1px solid #ccc;
                padding-bottom: 4px;
            }}

            table {{
                width: 100%;
                border-collapse: collapse;
                margin-bottom: 8px;
            }}

            thead {{
                display: table-header-group;
            }}

            th {{
                text-align: left;
                font-size: 11px;
                text-transform: uppercase;
                letter-spacing: 0.03em;
                color: #777;
                border-bottom: 1px solid #1a1a1a;
                padding: 6px 8px;
            }}

            td {{
                font-size: 12px;
                padding: 6px 8px;
                border-bottom: 1px solid #eee;
            }}

            tr {{ break-inside: avoid; }}
        </style>
    </head>
    <body>
        <h1>Bookstore Report</h1>
        <div class="subtitle">Generated on {today}</div>

        <div class="totals">
            <div>Total books<strong>{report_data['total_books']}</strong></div>
            <div>Average price<strong>£{report_data['average_price']:.2f}</strong></div>
        </div>

        <h2>Top 5 most expensive books</h2>
        <table>
            <thead>
                <tr><th>Title</th><th>Price</th><th>Rating</th></tr>
            </thead>
            <tbody>
                {expensives_books}
            </tbody>
        </table>

        <h2>All books ({len(all_books)})</h2>
        <table>
            <thead>
                <tr><th>Title</th><th>Price</th><th>Rating</th></tr>
            </thead>
            <tbody>
                {all_books_rows}
            </tbody>
        </table>
    </body>
    </html>
    """


def render_pdf(html: str, output_path: str):
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content(html)
        page.pdf(path= output_path, format="A4", print_background= True)
        browser.close()



if __name__ == "__main__":
    from pathlib import Path
    from app.report import get_report_data, get_all_books

    reports_dir = Path(__file__).resolve().parent.parent / "reports"
    reports_dir.mkdir(exist_ok=True)

    report_data = get_report_data()
    all_books = get_all_books()

    html = build_html(report_data, all_books)
    output_path = reports_dir / "test.pdf"

    render_pdf(html, str(output_path))