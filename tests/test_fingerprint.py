from fingerprint import template, findings, slack_message

def test_template_masks_variables():
    a = template("2026-12-16T10:00:00Z INFO checkout completed order_12345 in 87ms")
    b = template("2026-12-16T10:05:00Z INFO checkout completed order_99881 in 240ms")
    assert a == b == "INFO checkout completed <id> in <dur>"

def test_uuid_and_ip():
    assert template("conn from 10.0.0.12:5432 id 3f2b1c9a-1111-2222-3333-444455556666") == "conn from <ip> id <uuid>"

def test_new_and_spike():
    base = ["INFO ok 1"] * 100 + ["WARN retry 1"] * 2
    cur = ["INFO ok 2"] * 100 + ["WARN retry 3"] * 10 + ["ERROR pool exhausted 50"] * 6
    fs = findings(base, cur)
    assert fs[0]["kind"] == "new" and "ERROR" in fs[0]["template"]
    assert any(f["kind"] == "spike" and "retry" in f["template"] for f in fs)

def test_quiet_message():
    assert "nothing unusual" in slack_message([], "svc")
