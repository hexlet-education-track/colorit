from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_index_contains_interface_and_default_palette():
    response = client.get("/")

    assert response.status_code == 200
    assert "Соберите свою палитру" in response.text
    assert "#E76F51" in response.text
    assert '<html lang="ru">' in response.text


def test_palette_page_reacts_to_user_input():
    response = client.get("/palette", params={"base": "#336699", "mode": "triadic"})

    assert response.status_code == 200
    assert "#336699" in response.text
    assert "Триада" in response.text
    assert "/api/palette?base=%23336699&amp;mode=triadic" in response.text


def test_invalid_form_value_returns_visible_error():
    response = client.get("/palette", params={"base": "invalid", "mode": "analogous"})

    assert response.status_code == 422
    assert "Введите цвет в формате HEX" in response.text
    assert 'role="alert"' in response.text


def test_palette_api_returns_structured_result():
    response = client.get("/api/palette", params={"base": "336699", "mode": "monochrome"})
    payload = response.json()

    assert response.status_code == 200
    assert payload["base"] == "#336699"
    assert payload["mode"] == "monochrome"
    assert len(payload["swatches"]) == 5


def test_palette_api_rejects_unknown_mode():
    response = client.get("/api/palette", params={"mode": "unknown"})

    assert response.status_code == 422
    assert "Неизвестная схема" in response.json()["detail"]


def test_health_and_static_assets_are_available():
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/static/styles.css").status_code == 200
    assert client.get("/static/app.js").status_code == 200
    assert client.get("/static/favicon.svg").status_code == 200
