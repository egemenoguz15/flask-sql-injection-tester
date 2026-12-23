# SQL injection tester

A small Flask page that checks whether the parameters of a web address reach the database unescaped. It comes with a practice site, so you can see a vulnerable and a safe page side by side.

![The tester reports a likely vulnerable id parameter on the practice site](docs/result.jpg)

**Test only sites you own or have written permission to test.** Local addresses work right away; any other host has to be added by hand.

## Run it

Needs Python 3.11 or newer.

```bash
git clone https://github.com/egemenoguz15/flask-sql-injection-tester.git
cd flask-sql-injection-tester
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python demo_target.py            # practice site, port 5001
python app.py                    # tester, port 5000 (in a second terminal)
```

Open http://localhost:5000 and try these two addresses:

- `http://localhost:5001/vulnerable?id=1` builds its SQL text from the parameter
- `http://localhost:5001/safe?id=1` passes the parameter separately

To test another host you are allowed to test, name it when starting the tester:

```bash
ALLOWED_HOSTS=staging.example.com python app.py
```

## How it decides

For each parameter, the tester loads the page three times:

1. unchanged, which must show no database error
2. with one extra quote, which breaks a query that includes the value unescaped
3. with two extra quotes, which such a query accepts again

A parameter is reported only when the error appears in step 2 and is gone in step 3. The tester looks for messages of MySQL, PostgreSQL, SQLite, SQL Server and Oracle, not for general words like "error". It sends nothing but quotes and reads no data.

**What it misses:** sites that hide their database errors, numeric values placed in a query without quotes, form fields, cookies and headers. A clean result is not proof of safety.

## Tests

```bash
pip install pytest ruff
pytest
ruff check .
```

## Türkçe özet

Bir web adresindeki parametrelerin veritabanına korumasız ulaşıp ulaşmadığını denetleyen küçük bir Flask uygulaması. Yalnızca tırnak işareti gönderir, veri okumaz. Denemek için biri açık, biri güvenli iki sayfalık bir alıştırma sitesi içerir. Yalnızca size ait veya test izniniz olan sitelerde kullanın.
