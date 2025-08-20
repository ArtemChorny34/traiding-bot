"""
Trading Bot Package

Автоматизированный торговый бот для работы с сигналами Telegram и TradingView.
"""

__version__ = "1.0.0"
__author__ = "Trading Bot Team"
__description__ = "Automated Trading Bot with Telegram and TradingView integration"

# Основные модули
from .main import TradingBot
from .config import Config
from .models import Signal, SignalType, AlgorithmType, PatternType, TradeStatus
from .telegram_handler import TelegramHandler
from .trading_view_integration import TradingViewIntegration
from data import DataProvider
from .pattern_detector import PatternDetector
from .chart_monitor import ChartMonitor
from .trade_manager import TradeManager
from .algorithm_coordinator import AlgorithmCoordinator

__all__ = [
    "TradingBot",
    "Config", 
    "Signal",
    "SignalType",
    "AlgorithmType",
    "PatternType",
    "TradeStatus",
    "TelegramHandler",
    "TradingViewIntegration",
    "DataProvider",
    "PatternDetector",
    "ChartMonitor",
    "TradeManager",
    "AlgorithmCoordinator",
]
