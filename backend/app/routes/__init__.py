"""Register all API routes."""
from flask import Flask
from app.routes import health, user, scenarios, score, leaderboard


def register_routes(app: Flask):
    """Register all route blueprints."""
    app.register_blueprint(health.bp, url_prefix="/api")
    app.register_blueprint(user.bp, url_prefix="/api")
    app.register_blueprint(scenarios.bp, url_prefix="/api")
    app.register_blueprint(score.bp, url_prefix="/api")
    app.register_blueprint(leaderboard.bp, url_prefix="/api")
