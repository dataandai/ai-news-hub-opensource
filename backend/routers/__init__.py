"""
FastAPI Routers Package

This package contains all API endpoint routers organized by functional area.
"""

from . import health, newsletter, comments, websocket, articles, admin, agents, control, gdpr, subscriptions, billing, dashboard

__all__ = [
    "health",
    "newsletter", 
    "comments",
    "websocket",
    "articles",
    "admin",
    "agents",
    "control",
    "gdpr",
    "subscriptions",
    "billing",
    "dashboard",
]
