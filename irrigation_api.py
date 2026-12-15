"""Authenticated API endpoint for the transparent irrigation baseline."""

from flask import Blueprint, jsonify, request
from flask_login import login_required

from irrigation_engine import calculate_irrigation

irrigation_api = Blueprint("irrigation_api", __name__, url_prefix="/api/v1/irrigation")

_REQUIRED_FIELDS = {
    "area_m2",
    "et0_mm_day",
    "kc",
    "kc_source",
    "effective_rainfall_mm",
    "irrigation_efficiency",
}
_ALLOWED_FIELDS = _REQUIRED_FIELDS | {"soil_water_contribution_mm"}


@irrigation_api.route("/recommendations", methods=["POST"])
@login_required
def irrigation_recommendation():
    if not request.is_json:
        return jsonify({"error": "Content-Type must be application/json"}), 415

    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Request body must be a JSON object"}), 400

    missing = sorted(_REQUIRED_FIELDS - payload.keys())
    unknown = sorted(payload.keys() - _ALLOWED_FIELDS)
    if missing or unknown:
        return jsonify({"error": "Invalid request fields", "missing": missing, "unknown": unknown}), 400

    try:
        result = calculate_irrigation(**payload)
    except (TypeError, ValueError) as error:
        return jsonify({"error": str(error)}), 400

    return jsonify(result)
