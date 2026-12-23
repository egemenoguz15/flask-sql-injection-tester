"""Web page for the scanner."""

import os

from flask import Flask, render_template, request

from scanner import ScanError, scan

app = Flask(__name__)
app.config["ALLOWED_HOSTS"] = {
    host.strip().lower() for host in os.environ.get("ALLOWED_HOSTS", "").split(",") if host.strip()
}


@app.route("/", methods=["GET", "POST"])
def index():
    url = request.form.get("url", "").strip()
    findings = error = None
    if request.method == "POST":
        if not request.form.get("permission"):
            error = "Confirm that you are allowed to test this address."
        else:
            try:
                findings = scan(url, app.config["ALLOWED_HOSTS"])
            except ScanError as problem:
                error = str(problem)
    page = render_template("index.html", url=url, findings=findings, error=error)
    return page, 400 if error else 200


if __name__ == "__main__":
    app.run(port=5000)
