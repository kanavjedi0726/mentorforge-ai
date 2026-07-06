"""
agents/__init__.py

Exposes the four core agents so the FastAPI backend can import them
from a single namespace: `from agents import coordinator_agent`
"""

from agents.coordinator import coordinator_agent

__all__ = ["coordinator_agent"]
