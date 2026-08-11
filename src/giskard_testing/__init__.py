"""Layered LLM assurance examples built around stable Giskard OSS."""

from .config import Settings
from .llm_service import CustomerSupportService

__all__ = ["CustomerSupportService", "Settings"]
__version__ = "1.0.0"

