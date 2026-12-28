"""Automated test suite for FileSure CIN Checker (validator + Flask API)."""

from __future__ import annotations

import os
import sys

import pytest

# Ensure project root is importable when running pytest from any directory.
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app import create_app
from validator import (
    COMPANY_TYPE_CODES,
    EXAMPLE_CINS,
    MIN_INCORPORATION_YEAR,
    STATE_CODES,
    normalize_cin,
    validate_cin,
)


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------
@pytest.fixture
def client():
    """Return a Flask test client configured for testing."""
    app = create_app()
    app.config["TESTING"] = True
    with app.test_client() as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# 1. Normalization Tests
# ---------------------------------------------------------------------------
class TestNormalization:
    def test_uppercase_and_strip(self):
        assert normalize_cin("  l01631ka2010ptc096843  ") == "L01631KA2010PTC096843"

    def test_none_returns_empty_string(self):
        assert normalize_cin(None) == ""

    def test_non_string_raises_type_error(self):
        with pytest.raises(TypeError):
            normalize_cin(12345)


# ---------------------------------------------------------------------------
# 2. Valid-Format CIN Tests
# ---------------------------------------------------------------------------
class TestValidFormat:
    @pytest.mark.parametrize("example", EXAMPLE_CINS)
    def test_all_example_cins_are_valid(self, example):
        result = validate_cin(example["cin"], current_year=2026)
        assert result["valid"] is True
        assert result["status"] == "valid_format"
        assert result["format_only"] is True
        assert result["errors"] == []
        assert len(result["segments"]) == 6

    def test_lowercase_with_surrounding_spaces_is_accepted(self):
        result = validate_cin("  u72900mh2020ptc123456\t ", current_year=2026)
        assert result["valid"] is True
        assert result["cin"] == "U72900MH2020PTC123456"

    def test_extracts_all_six_components_accurately(self):
        result = validate_cin("L01631KA2010PTC096843", current_year=2026)
        details = result["details"]
        assert details["listing_status"]["code"] == "L"
        assert "Listed" in details["listing_status"]["description"]
        assert details["industry_code"]["code"] == "01631"
        assert details["state_code"]["code"] == "KA"
        assert details["state_code"]["description"] == "Karnataka"
        assert details["incorporation_year"]["code"] == "2010"
        assert details["company_type"]["code"] == "PTC"
        assert details["company_type"]["description"] == "Private Limited Company"
        assert details["registration_number"]["code"] == "096843"

    @pytest.mark.parametrize("code", sorted(COMPANY_TYPE_CODES))
    def test_all_supported_company_types(self, code):
        cin = f"U12345MH2020{code}000123"
        result = validate_cin(cin, current_year=2026)
        assert result["valid"] is True
        assert result["details"]["company_type"]["code"] == code

    @pytest.mark.parametrize("state", ["MH", "DL", "TS", "TG", "OD", "OR", "UT", "UR", "AN", "LA"])
    def test_current_and_legacy_state_codes(self, state):
        cin = f"U12345{state}2018PTC000789"
        result = validate_cin(cin, current_year=2026)
        assert result["valid"] is True
        assert result["details"]["state_code"]["code"] == state

    def test_every_state_code_in_dictionary_passes(self):
        for state in STATE_CODES:
            cin = f"U55555{state}2015PLC000001"
            assert validate_cin(cin, current_year=2026)["valid"] is True

    def test_disclaimer_always_present(self):
        valid_res = validate_cin("L01631KA2010PTC096843", current_year=2026)
        invalid_res = validate_cin("", current_year=2026)
        assert "not verify" in valid_res["disclaimer"].lower()
        assert "not verify" in invalid_res["disclaimer"].lower()


# ---------------------------------------------------------------------------
# 3. Empty, Non-String, Length, and Character Tests
# ---------------------------------------------------------------------------
class TestInputErrors:
    @pytest.mark.parametrize("raw", ["", "   ", "\n\t", None])
    def test_empty_inputs(self, raw):
        result = validate_cin(raw, current_year=2026)
        assert result["valid"] is False
        assert result["status"] == "invalid_format"
        assert result["errors"][0]["field"] == "CIN"

    def test_non_string_input_handled_gracefully(self):
        result = validate_cin(123456789012345678901, current_year=2026)
        assert result["valid"] is False
        assert result["errors"][0]["field"] == "CIN"

    @pytest.mark.parametrize(
        "raw,expected_hint",
        [
            ("L01631KA2010PTC09684", "too short"),    # 20 chars
            ("L01631KA2010PTC0968431", "too long"),   # 22 chars
            ("ABC", "too short"),
        ],
    )
    def test_incorrect_length(self, raw, expected_hint):
        result = validate_cin(raw, current_year=2026)
        assert result["valid"] is False
        assert result["errors"][0]["field"] == "Length"
        assert expected_hint in result["message"]

    @pytest.mark.parametrize(
        "raw",
        [
            "L01631-KA-2010-PTC-096843",
            "L01631 KA2010PTC096843",
            "L01631KA2010PTC09684@",
            "L01631KA2010PTC09684_",
            "L01631KA2010PTC09684$",
        ],
    )
    def test_invalid_characters(self, raw):
        result = validate_cin(raw, current_year=2026)
        assert result["valid"] is False
        assert result["errors"][0]["field"] == "Characters"


# ---------------------------------------------------------------------------
# 4. Component-Level Validation Tests
# ---------------------------------------------------------------------------
class TestComponentValidation:
    def test_invalid_listing_status(self):
        result = validate_cin("X01631KA2010PTC096843", current_year=2026)
        assert result["valid"] is False
        fields = [e["field"] for e in result["errors"]]
        assert "Listing Status" in fields
        assert result["details"]["listing_status"]["valid"] is False

    def test_invalid_industry_code_non_digit(self):
        result = validate_cin("L01A31KA2010PTC096843", current_year=2026)
        assert result["valid"] is False
        assert "Industry Code" in [e["field"] for e in result["errors"]]

    def test_invalid_industry_code_all_zeros(self):
        result = validate_cin("L00000KA2010PTC096843", current_year=2026)
        assert result["valid"] is False
        assert "Industry Code" in [e["field"] for e in result["errors"]]

    @pytest.mark.parametrize("bad_state", ["ZZ", "XX", "12", "K1"])
    def test_invalid_state_code(self, bad_state):
        result = validate_cin(f"L01631{bad_state}2010PTC096843", current_year=2026)
        assert result["valid"] is False
        assert "State Code" in [e["field"] for e in result["errors"]]

    @pytest.mark.parametrize("bad_year", ["1849", "0000", "2027", "9999", "20AB"])
    def test_invalid_incorporation_year(self, bad_year):
        result = validate_cin(f"L01631KA{bad_year}PTC096843", current_year=2026)
        assert result["valid"] is False
        assert "Incorporation Year" in [e["field"] for e in result["errors"]]

    @pytest.mark.parametrize("bad_type", ["XYZ", "AAA", "P1C", "123"])
    def test_invalid_company_type(self, bad_type):
        result = validate_cin(f"L01631KA2010{bad_type}096843", current_year=2026)
        assert result["valid"] is False
        assert "Company Type" in [e["field"] for e in result["errors"]]

    @pytest.mark.parametrize("bad_reg", ["000000", "09684A", "ABCDEF"])
    def test_invalid_registration_number(self, bad_reg):
        result = validate_cin(f"L01631KA2010PTC{bad_reg}", current_year=2026)
        assert result["valid"] is False
        assert "Registration Number" in [e["field"] for e in result["errors"]]

    def test_multiple_errors_reported_together(self):
        result = validate_cin("Z00000XX2099XYZ000000", current_year=2026)
        assert result["valid"] is False
        assert len(result["errors"]) == 6


# ---------------------------------------------------------------------------
# 5. Boundary Conditions
# ---------------------------------------------------------------------------
class TestBoundaries:
    def test_min_year_valid_and_below_invalid(self):
        valid_min = f"U00001MH{MIN_INCORPORATION_YEAR}PTC000001"
        invalid_below = f"U00001MH{MIN_INCORPORATION_YEAR - 1}PTC000001"
        assert validate_cin(valid_min, current_year=2026)["valid"] is True
        assert validate_cin(invalid_below, current_year=2026)["valid"] is False

    def test_current_year_valid_and_future_year_invalid(self):
        assert validate_cin("U00001MH2026PTC000001", current_year=2026)["valid"] is True
        assert validate_cin("U00001MH2027PTC000001", current_year=2026)["valid"] is False

    def test_registration_and_industry_lower_upper_bounds(self):
        assert validate_cin("U00001KA2020PTC000001", current_year=2026)["valid"] is True
        assert validate_cin("L99999KA2020PLC999999", current_year=2026)["valid"] is True
        assert validate_cin("U00000KA2020PTC000001", current_year=2026)["valid"] is False
        assert validate_cin("U00001KA2020PTC000000", current_year=2026)["valid"] is False


# ---------------------------------------------------------------------------
# 6. Flask Web App & API Integration Tests
# ---------------------------------------------------------------------------
class TestFlaskEndpoints:
    def test_home_page_loads(self, client):
        response = client.get("/")
        assert response.status_code == 200
        body = response.get_data(as_text=True)
        assert "CIN Checker" in body
        assert "Naga Naresh" in body
        assert response.headers.get("X-Content-Type-Options") == "nosniff"
        assert response.headers.get("X-Frame-Options") == "DENY"

    def test_health_endpoint(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.get_json()["status"] == "ok"

    def test_examples_endpoint(self, client):
        response = client.get("/api/examples")
        assert response.status_code == 200
        data = response.get_json()
        assert len(data["examples"]) >= 1

    def test_api_validate_valid_cin(self, client):
        response = client.post(
            "/api/validate",
            json={"cin": "l01631ka2010ptc096843"},
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["valid"] is True
        assert data["cin"] == "L01631KA2010PTC096843"
        assert data["details"]["state_code"]["description"] == "Karnataka"

    def test_api_validate_invalid_cin(self, client):
        response = client.post(
            "/api/validate",
            json={"cin": "Z01631ZZ2099XYZ000000"},
        )
        assert response.status_code == 200
        data = response.get_json()
        assert data["valid"] is False
        assert len(data["errors"]) >= 4

    def test_api_validate_empty_cin(self, client):
        response = client.post("/api/validate", json={"cin": ""})
        assert response.status_code == 200
        assert response.get_json()["valid"] is False

    def test_api_validate_missing_cin_field(self, client):
        response = client.post("/api/validate", json={})
        assert response.status_code == 400
        assert response.get_json()["status"] == "bad_request"

    def test_api_validate_non_json_body(self, client):
        response = client.post("/api/validate", data="cin=L01631KA2010PTC096843")
        assert response.status_code == 400

    def test_api_validate_wrong_method(self, client):
        response = client.get("/api/validate")
        assert response.status_code == 405

    def test_api_unknown_route_returns_404_json(self, client):
        response = client.get("/api/does-not-exist")
        assert response.status_code == 404
        assert "error" in response.get_json()
