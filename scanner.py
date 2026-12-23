"""Finds URL parameters whose value reaches a database query unescaped.

Only quote characters are sent. Nothing is read from or written to the database.
"""

import re
from dataclasses import dataclass
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

import requests

LOCAL_HOSTS = {"localhost", "127.0.0.1", "::1"}
TIMEOUT = 5

# Messages that databases and their drivers print, rather than words like "error" or "sql"
# that appear on many healthy pages.
DATABASE_ERRORS = {
    "MySQL": r"You have an error in your SQL syntax|mysqli?_fetch|MySqlException",
    "PostgreSQL": r"unterminated quoted string|syntax error at or near|PSQLException",
    "SQLite": r"unrecognized token:|sqlite3\.OperationalError|SQLITE_ERROR",
    "SQL Server": r"Unclosed quotation mark|Incorrect syntax near",
    "Oracle": r"\bORA-\d{5}\b",
}


class ScanError(Exception):
    """A problem to show to the user."""


@dataclass(frozen=True)
class Finding:
    parameter: str
    database: str


def database_error(text: str) -> str | None:
    for database, pattern in DATABASE_ERRORS.items():
        if re.search(pattern, text, re.IGNORECASE):
            return database
    return None


def check_target(url: str, allowed_hosts: set[str] = frozenset()) -> list[tuple[str, str]]:
    """Return the URL's parameters, or explain why it cannot be tested."""
    try:
        parts = urlsplit(url)
        host = parts.hostname
    except ValueError:
        host = None
    if not host or parts.scheme not in ("http", "https"):
        raise ScanError("Enter a full address that starts with http:// or https://.")
    if host not in LOCAL_HOSTS | allowed_hosts:
        raise ScanError(f"{host} is not on the list of allowed hosts. See the README to add it.")
    parameters = parse_qsl(parts.query, keep_blank_values=True)
    if not parameters:
        raise ScanError("The address needs at least one parameter, such as ?id=1.")
    return parameters


def scan(url: str, allowed_hosts: set[str] = frozenset()) -> list[Finding]:
    parameters = check_target(url, allowed_hosts)
    parts = urlsplit(url)

    def fetch(position: int | None = None, suffix: str = "") -> str:
        query = [(name, value + suffix if i == position else value)
                 for i, (name, value) in enumerate(parameters)]
        address = urlunsplit(parts._replace(query=urlencode(query), fragment=""))
        try:
            # Redirects could lead to a host that is not allowed.
            return requests.get(address, timeout=TIMEOUT, allow_redirects=False).text
        except requests.RequestException:
            raise ScanError("The address did not answer, so the test is incomplete.") from None

    if database_error(fetch()):
        raise ScanError("The page already shows a database error, so the test cannot tell more.")

    findings = []
    for position, (name, _) in enumerate(parameters):
        database = database_error(fetch(position, "'"))
        # A second quote closes the first one: the error should be gone again.
        if database and not database_error(fetch(position, "''")):
            findings.append(Finding(name, database))
    return findings
