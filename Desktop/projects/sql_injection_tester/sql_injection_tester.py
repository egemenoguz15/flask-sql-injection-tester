from flask import Flask, request, render_template
import requests
import urllib.parse
try:
    from payloads import payloads
except ImportError:
    # If running as a script from the same directory
    try:
        from .payloads import payloads
    except ImportError:
        # Fallback if python path isn't set up as expected for imports
        import sys
        import os
        sys.path.append(os.path.dirname(os.path.abspath(__file__)))
        from payloads import payloads

app = Flask(__name__)

# SQL Injection testi fonksiyonu
def test_sql_injection(url):
    parsed_url = urllib.parse.urlparse(url)
    query_params = urllib.parse.parse_qs(parsed_url.query)
    results = []

    for param in query_params:
        for payload in payloads:
            test_params = query_params.copy()
            # Replace the parameter value with the payload
            test_params[param] = payload
            test_query = urllib.parse.urlencode(test_params, doseq=True)
            test_url = f"{parsed_url.scheme}://{parsed_url.netloc}{parsed_url.path}?{test_query}"
            try:
                response = requests.get(test_url, timeout=5)
                # SQL hatası içeren yanıtları kontrol etme
                # Note: This is a basic check and might have false positives if the page content naturally contains these words.
                if any(error in response.text.lower() for error in ["sql", "syntax", "mysql", "exception", "error"]):
                    results.append((param, payload, test_url))
            except requests.exceptions.RequestException:
                pass
    return results

@app.route("/", methods=["GET", "POST"])
def index():
    results = None
    if request.method == "POST":
        target_url = request.form.get("url")
        if target_url:
            results = test_sql_injection(target_url)
    return render_template("index.html", results=results)

if __name__ == "__main__":
    app.run(debug=True)
