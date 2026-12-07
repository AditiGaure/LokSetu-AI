import os
import sys

ROOT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app import app  # noqa: E402


def test_health_and_homepage():
    client = app.test_client()
    res = client.get("/")
    assert res.status_code == 200
    assert b"LokSetu AI" in res.data

    health = client.get("/api/health")
    assert health.status_code == 200
    data = health.get_json()
    assert data["status"] == "ok"
    assert data["model_file_present"] is True
    assert data["pricing_engine_loaded"] is True
    assert len(data["labels_loaded"]) == 5


def test_products_live_hides_drafts():
    client = app.test_client()
    res = client.get("/api/products?scope=live")
    assert res.status_code == 200
    data = res.get_json()
    assert all(p["status"] == "PUBLISHED_LIVE" for p in data["products"])


def test_detect_craft_and_fair_pricing():
    client = app.test_client()
    res = client.post("/api/detect-craft", json={"craft_hint": "Bhandara Karvati Kathi Sarees"})
    assert res.status_code == 200
    data = res.get_json()
    assert data["craft_type"] == "Bhandara Karvati Kathi Sarees"
    assert data["pricing"]["recommended_direct_price"] == 10080.0


def test_ai_sahayak_all_six_languages():
    client = app.test_client()
    for lang in ("en", "hi", "mr", "gu", "bn", "ta"):
        res = client.post(
            "/api/ai-sahayak",
            json={"spoken_text": "What is the fair price?", "craft_type": "Wardha Bamboo Crafts", "lang": lang},
        )
        assert res.status_code == 200
        data = res.get_json()
        assert data["sahayak_answer_local"]
        assert data["product_explain_local"]["what_it_is"]
        assert data["product_explain_local"]["how_it_is_made"]
        assert data["product_explain_local"]["why_special"]


def test_checkout_blocks_cod():
    client = app.test_client()
    res = client.post("/api/checkout", json={"product_id": "WRD-BAM-131033", "payment_method": "COD"})
    assert res.status_code == 400
    data = res.get_json()
    assert data["approved"] is False
    assert data["error_code"] == "COD_BLOCKED_ANTI_FRAUD"


def test_security_headers_and_upload_validation():
    import io

    client = app.test_client()
    home = client.get("/")
    assert home.headers.get("X-Content-Type-Options") == "nosniff"
    assert home.headers.get("X-Frame-Options") == "SAMEORIGIN"

    # Reject non-image / disguised script uploads
    bad_img = client.post(
        "/api/detect-craft",
        data={"image": (io.BytesIO(b"<script>alert(1)</script>"), "payload.html")},
        content_type="multipart/form-data",
    )
    assert bad_img.status_code == 400

    # Reject invalid non-WAV audio uploads
    bad_wav = client.post(
        "/api/speech-to-text",
        data={"audio": (io.BytesIO(b"MZ_FAKE_EXE_BYTES_123456789012345678901234567890"), "bad.wav")},
        content_type="multipart/form-data",
    )
    assert bad_wav.status_code == 400
