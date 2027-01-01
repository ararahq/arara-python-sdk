import pytest

from arara_api_sdk import verify_webhook_signature

SECRET = "whsec_test_0123456789abcdefghijklmnopqrstuvwxyzABCDE"
TIMESTAMP = "1767225600"
BODY = (
    b'{"event":"webhook.test","apiVersion":"2026-05-13","data":{"test":true},'
    b'"timestamp":"2026-01-01T00:00:00Z",'
    b'"organizationId":"00000000-0000-0000-0000-000000000001"}'
)
SIGNATURE = "sha256=a3a88f2af4a4be4858ab9f1adde72cbbfd69bc5adfe10615eef32cb475dc5589"
NOW = 1767225610


def verify(**overrides):
    """Verify the contract vector, overriding one input at a time."""
    args = {
        "payload": BODY,
        "signature": SIGNATURE,
        "timestamp": TIMESTAMP,
        "secret": SECRET,
        "now": NOW,
    }
    args.update(overrides)
    return verify_webhook_signature(**args)


def test_accepts_the_contract_vector_as_bytes_or_text():
    """Test the signature computed by the API."""
    assert verify() is True
    assert verify(payload=BODY.decode()) is True


@pytest.mark.parametrize(
    "overrides",
    [
        {"payload": BODY + b" "},
        {"secret": "whsec_other"},
        {"timestamp": "1767225601"},
        {"signature": SIGNATURE[len("sha256=") :]},
        {"signature": "sha256=\u00e9"},
        {"signature": None},
        {"timestamp": None},
        {"timestamp": "abc"},
        {"secret": ""},
        {"now": NOW + 3600},
        {"now": NOW - 3600},
    ],
)
def test_rejects_anything_else(overrides):
    """Test tampering, missing headers and stale deliveries."""
    assert verify(**overrides) is False


def test_tolerance_can_be_disabled():
    """Test that tolerance_seconds=None accepts an old delivery."""
    assert verify(now=NOW + 3600, tolerance_seconds=None) is True
