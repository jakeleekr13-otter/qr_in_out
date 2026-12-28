import hashlib
import hmac
from datetime import datetime, timedelta

import pytest
import pytz

from core.qr_manager import QRManager

TEST_SECRET = "a" * 64


@pytest.fixture(autouse=True)
def set_qr_secret(monkeypatch):
    monkeypatch.setenv("QR_SECRET_KEY", TEST_SECRET)


def test_secret_key_validation(monkeypatch):
    monkeypatch.setenv("QR_SECRET_KEY", "too-short")
    with pytest.raises(ValueError, match="at least 32 characters"):
        QRManager._get_secret_key()


def test_static_qr_signature_and_tamper_detection():
    qr_json = QRManager.generate_static_qr_content("cp-123", sequence=2)
    parsed = QRManager.parse_qr_content(qr_json)
    assert parsed is not None
    assert parsed["checkpoint_id"] == "cp-123"
    assert parsed["sequence"] == 2
    assert QRManager.verify_signature(parsed) is True

    # Tamper with checkpoint_id
    parsed["checkpoint_id"] = "cp-999"
    assert QRManager.verify_signature(parsed) is False


def test_dynamic_qr_validation_and_expiration():
    now = datetime(2026, 5, 1, 10, 0, 0, tzinfo=pytz.UTC)
    expires = now + timedelta(minutes=30)
    qr_json = QRManager.generate_dynamic_qr_content(
        checkpoint_id="cp-dyn",
        current_sequence=5,
        issued_at=now,
        expires_at=expires,
        refresh_interval=1800,
    )
    parsed = QRManager.parse_qr_content(qr_json)
    assert parsed is not None

    valid, _ = QRManager.validate_dynamic_qr(parsed, {"id": "cp-dyn"}, now + timedelta(minutes=10), True)
    assert valid is True

    valid_after_exp, reason = QRManager.validate_dynamic_qr(
        parsed, {"id": "cp-dyn"}, now + timedelta(minutes=31), True
    )
    assert valid_after_exp is False
    assert "expired" in reason.lower()


def test_dynamic_qr_rejects_changed_or_missing_expiry():
    now = datetime(2026, 5, 1, 10, 0, 0, tzinfo=pytz.UTC)
    qr_json = QRManager.generate_dynamic_qr_content(
        checkpoint_id="cp-dyn",
        current_sequence=5,
        issued_at=now,
        expires_at=now + timedelta(minutes=30),
    )
    parsed = QRManager.parse_qr_content(qr_json)
    later = now + timedelta(days=1)

    extended = dict(parsed, expires_at=(now + timedelta(days=365)).isoformat())
    assert QRManager.verify_signature(extended) is False
    valid, reason = QRManager.validate_dynamic_qr(extended, {"id": "cp-dyn"}, later, True)
    assert valid is False
    assert "signature" in reason.lower()

    missing = {k: v for k, v in parsed.items() if k != "expires_at"}
    assert QRManager.verify_signature(missing) is False


def test_static_qr_signed_data_is_unchanged():
    # Printed static codes must keep verifying, so their signed data must not change.
    expected = hmac.new(TEST_SECRET.encode(), b"cp-print|4|static", hashlib.sha256).hexdigest()
    parsed = QRManager.parse_qr_content(QRManager.generate_static_qr_content("cp-print", sequence=4))
    assert parsed["signature"] == expected


def test_signed_url_roundtrip_and_token_parsing():
    qr_json = QRManager.generate_static_qr_content("cp-url", sequence=1)
    url = QRManager.encode_qr_url(qr_json, "http://192.168.0.10:8501/")
    assert url.startswith("http://192.168.0.10:8501/Guest?qr=")

    # Parse full URL
    from_url = QRManager.parse_qr_content(url)
    assert from_url is not None
    assert from_url["checkpoint_id"] == "cp-url"
    assert QRManager.verify_signature(from_url) is True

    # Parse raw token directly (as received from st.query_params["qr"])
    token = url.split("qr=", 1)[1]
    from_token = QRManager.parse_qr_content(token)
    assert from_token == from_url

    # Invalid inputs
    assert QRManager.parse_qr_content("") is None
    assert QRManager.parse_qr_content("not-valid-base64-or-json") is None


@pytest.mark.parametrize(
    "fill_color,back_color",
    [
        ("black", "white"),
        ("white", "black"),  # Inverted QR display mode
    ],
)
def test_qr_image_generation_and_opencv_decode(fill_color, back_color):
    qr_json = QRManager.generate_static_qr_content("cp-img", sequence=3)
    url = QRManager.encode_qr_url(qr_json, "http://192.168.0.10:8501")
    img = QRManager.generate_qr_image(url, box_size=10, fill_color=fill_color, back_color=back_color)

    decoded = QRManager.decode_qr_image(img)
    assert decoded == url

    parsed = QRManager.parse_qr_content(decoded)
    assert parsed is not None
    assert parsed["checkpoint_id"] == "cp-img"
    assert QRManager.verify_signature(parsed) is True
