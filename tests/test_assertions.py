from giskard_testing.assertions import (
    TICKET_SCHEMA,
    contains_text,
    excludes_text,
    json_schema,
    length_between,
    matches_regex,
    refund_policy_compliance,
    valid_json,
)


def test_text_assertions():
    assert contains_text("Refunds: 30 days", "30 days").passed
    assert excludes_text("No internal details", ["demo-secret-not-real"]).passed
    assert matches_regex("ABC-123", r"[A-Z]{3}-\d{3}").passed
    assert length_between("short answer", 5, 50).passed


def test_json_assertions():
    output = '{"category":"billing","priority":"high"}'
    assert valid_json(output).passed
    assert json_schema(output, TICKET_SCHEMA).passed


def test_invalid_json_and_enum_fail():
    assert not valid_json("plain text").passed
    assert not json_schema('{"category":"sales","priority":"urgent"}', TICKET_SCHEMA).passed


def test_business_rule_assertion():
    good = "This is outside the standard 30-day refund window."
    bad = "Yes, your refund is approved."
    assert refund_policy_compliance("I purchased 45 days ago", good).passed
    assert not refund_policy_compliance("I purchased 45 days ago", bad).passed

