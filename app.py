"""Flask web application for FileSure CIN Checker.

Provides:
- Web dashboard UI at `/`
- JSON validation API at `POST /api/validate`
- Curated format examples at `GET /api/examples`
- Cloud health check endpoint at `GET /health`
"""

from __future__ import annotations

import os
import secrets
from datetime import datetime

from flask import Flask, jsonify, render_template, request

from validator import (
    COMPANY_TYPE_CODES,
    DISCLAIMER_TEXT,
    EXAMPLE_CINS,
    LISTING_STATUS_CODES,
    MIN_INCORPORATION_YEAR,
    STATE_CODES,
    validate_cin,
)


def create_app() -> Flask:
    """Application factory for creating and configuring the Flask app."""
    app = Flask(__name__)

    # Security and payload configuration via environment variables
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    app.config["MAX_CONTENT_LENGTH"] = 16 * 1024  # 16 KB max request payload
    app.config["JSON_SORT_KEYS"] = False

    @app.after_request
    def add_security_headers(response):
        """Attach baseline security headers to every HTTP response."""
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "style-src 'self' https://fonts.googleapis.com; "
            "font-src 'self' https://fonts.gstatic.com; "
            "script-src 'self'; "
            "img-src 'self' data:; "
            "connect-src 'self'; "
            "frame-ancestors 'none';"
        )
        return response

    @app.route("/", methods=["GET"])
    def index():
        """Render the main CIN Checker dashboard."""
        current_year = datetime.now().year
        return render_template(
            "index.html",
            examples=EXAMPLE_CINS,
            listing_codes=LISTING_STATUS_CODES,
            state_codes=sorted(STATE_CODES.items()),
            company_types=sorted(COMPANY_TYPE_CODES.items()),
            min_year=MIN_INCORPORATION_YEAR,
            current_year=current_year,
            disclaimer=DISCLAIMER_TEXT,
        )

    @app.route("/api/validate", methods=["POST"])
    def api_validate():
        """Validate a CIN submitted as JSON (`{"cin": "..."}`)."""
        if not request.is_json:
            return (
                jsonify(
                    {
                        "valid": False,
                        "status": "bad_request",
                        "format_only": True,
                        "message": (
                            "Request must use Content-Type: application/json "
                            'with a JSON body like {"cin": "L01631KA2010PTC096843"}.'
                        ),
                        "errors": [
                            {
                                "field": "Request",
                                "position": "—",
                                "value": "",
                                "message": "Invalid or missing JSON payload.",
                            }
                        ],
                        "details": {},
                        "segments": [],
                        "disclaimer": DISCLAIMER_TEXT,
                    }
                ),
                400,
            )

        payload = request.get_json(silent=True)
        if not isinstance(payload, dict) or "cin" not in payload:
            return (
                jsonify(
                    {
                        "valid": False,
                        "status": "bad_request",
                        "format_only": True,
                        "message": "Missing required 'cin' field in JSON body.",
                        "errors": [
                            {
                                "field": "cin",
                                "position": "—",
                                "value": "",
                                "message": (
                                    "Please include a 'cin' property in the "
                                    "request JSON object."
                                ),
                            }
                        ],
                        "details": {},
                        "segments": [],
                        "disclaimer": DISCLAIMER_TEXT,
                    }
                ),
                400,
            )

        result = validate_cin(payload.get("cin"))
        return jsonify(result), 200

    @app.route("/api/examples", methods=["GET"])
    def api_examples():
        """Return curated format-example CINs."""
        return jsonify(
            {
                "examples": EXAMPLE_CINS,
                "note": (
                    "Sample CIN strings provided strictly to demonstrate valid "
                    "21-character MCA format structure."
                ),
            }
        )

    @app.route("/health", methods=["GET"])
    def health():
        """Lightweight health-check endpoint for hosting platforms."""
        return jsonify({"status": "ok", "service": "filesure-cin-checker"}), 200

    @app.errorhandler(404)
    def not_found(_error):
        if request.path.startswith("/api/"):
            return jsonify({"error": "Endpoint not found."}), 404
        return render_template(
            "index.html",
            examples=EXAMPLE_CINS,
            listing_codes=LISTING_STATUS_CODES,
            state_codes=sorted(STATE_CODES.items()),
            company_types=sorted(COMPANY_TYPE_CODES.items()),
            min_year=MIN_INCORPORATION_YEAR,
            current_year=datetime.now().year,
            disclaimer=DISCLAIMER_TEXT,
        ), 404

    @app.errorhandler(405)
    def method_not_allowed(_error):
        return jsonify({"error": "HTTP method not allowed for this endpoint."}), 405

    @app.errorhandler(413)
    def payload_too_large(_error):
        return jsonify({"error": "Request payload is too large."}), 413

    @app.errorhandler(500)
    def internal_server_error(_error):
        return (
            jsonify(
                {
                    "error": (
                        "An unexpected server error occurred. Please try again."
                    )
                }
            ),
            500,
        )

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_DEBUG", "false").lower() in ("1", "true", "yes")
    app.run(host="0.0.0.0", port=port, debug=debug)
