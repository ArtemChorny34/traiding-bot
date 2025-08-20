"""
Telegram integration module for trading bot.

This module handles all Telegram-related functionality including:
- Message parsing and signal extraction
- Bot communication and notifications
- Admin interface management
"""

from .handler import TelegramHandler

__all__ = ['TelegramHandler']
