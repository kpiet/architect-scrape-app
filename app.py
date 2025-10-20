import io
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, send_file, flash
from scrapers.riba import scrape_riba_practices
from scrapers.arb import scrape_arb_register

app = Flask(__name__)
app.secret_key = "dev-secret-change-me"  # replace in production

LAST_DF = None  # in-memory storage for last result

@app.route("/", methods=["GET", "POST"])
def index():
    global LAST_DF
    if request.method == "POST":
        source = request.form.get("source")
        query = request.form.get("query", "London")
        pages = int(request.form.get("pages", "5"))
        delay = float(request.form.get("delay", "1.5"))
        try:
            if source == "RIBA":
                rows = scrape_riba_practices(query=query, max_pages=pages, delay=delay)
            else:
                rows = scrape_arb_register(query=query, max_pages=pages, delay=delay)
            LAST_DF = pd.DataFrame(rows)
            if LAST_DF.empty:
                flash("Scrape completed — no rows found. Try adjusting your query or pages.", "warning")
            else:
                flash(f"Scraped {len(LAST_DF)} rows from {source}.", "success")
        except Exception as e:
            flash(f"Error during scraping: {e}", "danger")
        return redirect(url_for("index"))
    return render_template("index.html", table=(LAST_DF.to_dict(orient="records") if isinstance(LAST_DF, pd.DataFrame) else None), columns=(list(LAST_DF.columns) if isinstance(LAST_DF, pd.DataFrame) and not LAST_DF.empty else None))

@app.route("/download.csv")
def download_csv():
    global LAST_DF
    if LAST_DF is None or LAST_DF.empty:
        flash("Nothing to download yet. Run a scrape first.", "warning")
        return redirect(url_for("index"))
    buf = io.StringIO()
    LAST_DF.to_csv(buf, index=False)
    mem = io.BytesIO(buf.getvalue().encode("utf-8"))
    return send_file(mem, mimetype="text/csv", as_attachment=True, download_name="architects.csv")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
