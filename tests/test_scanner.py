import threading

import pytest
from werkzeug.serving import make_server

from app import app
from demo_target import app as target
from scanner import Finding, ScanError, check_target, database_error, scan


@pytest.fixture(scope="module")
def site():
    server = make_server("127.0.0.1", 0, target)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


@pytest.fixture
def client():
    return app.test_client()


def test_finds_only_the_vulnerable_parameter(site):
    assert scan(f"{site}/vulnerable?page=3&id=1") == [Finding("id", "SQLite")]


def test_safe_page_has_no_findings(site):
    assert scan(f"{site}/safe?id=1") == []


def test_page_that_is_already_broken_is_not_reported(site):
    with pytest.raises(ScanError, match="already shows"):
        scan(f"{site}/vulnerable?id='")


def test_ordinary_words_are_not_errors():
    assert database_error("Learn SQL syntax: error handling and exceptions in MySQL") is None


@pytest.mark.parametrize(("url", "reason"), [
    ("example.com?id=1", "full address"), ("ftp://localhost/?id=1", "full address"),
    ("http://[bad?id=1", "full address"), ("http://localhost/", "at least one parameter"),
    ("http://example.com/?id=1", "not on the list"),
    ("http://localhost@example.com/?id=1", "not on the list"),
])
def test_unsuitable_targets_are_refused(url, reason):
    with pytest.raises(ScanError, match=reason):
        check_target(url)


def test_a_host_can_be_allowed():
    assert check_target("http://example.com/?id=&b=2", {"example.com"}) == [("id", ""), ("b", "2")]


def test_unreachable_site_is_not_called_clean():
    with pytest.raises(ScanError, match="did not answer"):
        scan("http://127.0.0.1:9/?id=1")


def test_page_reports_a_finding(client, site):
    reply = client.post("/", data={"url": f"{site}/vulnerable?id=1", "permission": "on"})
    assert reply.status_code == 200 and "Likely vulnerable" in reply.text


def test_page_requires_permission(client, site):
    reply = client.post("/", data={"url": f"{site}/vulnerable?id=1"})
    assert reply.status_code == 400 and "allowed to test" in reply.text
