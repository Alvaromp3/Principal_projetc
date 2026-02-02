"""Health check endpoint."""
from flask import Blueprint, jsonify

bp = Blueprint("health", __name__)


@bp.route("/health", methods=["GET"])
def health():
    """Health check endpoint."""
    return jsonify({"ok": True})
