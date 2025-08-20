#!/usr/bin/env python3
"""
Quantum Trading Bot - Main Entry Point

A professional trading bot that integrates with Telegram for signal processing
and TradingView for chart analysis. Supports multiple algorithms for different
trading strategies.

Author: Trading Bot Team
License: MIT
"""

import asyncio
import logging
import signal
import sys
import os
from datetime import datetime
from typing import Optional
from pathlib import Path

# Add project root to Python path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

try:
    from config import Config
    from models import Signal
    from data.data_provider import DataProvider
    from trading.pattern_detector import PatternDetector
    from trading.trading_view_integration import TradingViewIntegration
    from trading.chart_monitor import ChartMonitor
    from trading.trade_manager import TradeManager
    from trading.algorithm_coordinator import AlgorithmCoordinator
    from telegram.handler import TelegramHandler
except ImportError as e:
    print(f"❌ Import error: {e}")
    print("Make sure all dependencies are installed: pip install -r requirements.txt")
    sys.exit(1)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('trading_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)


class TradingBot:
    """
    Main trading bot class that orchestrates all components.
    
    This class initializes and manages all bot components including:
    - Telegram integration for signal processing
    - Data providers for market information
    - Trading algorithms and pattern detection
    - Chart monitoring and TradingView integration
    """
    
    def __init__(self) -> None:
        """Initialize the trading bot with all required components."""
        logger.info("🤖 Initializing Quantum Trading Bot...")
        
        # Validate configuration
        if not self._validate_config():
            raise ValueError("❌ Invalid configuration. Check your .env files.")
        
        # Initialize components
        self.data_provider = DataProvider()
        self.pattern_detector = PatternDetector()
        self.trading_view = TradingViewIntegration()
        self.trade_manager = TradeManager(self.data_provider)
        self.chart_monitor = ChartMonitor(
            self.data_provider,
            self.pattern_detector,
            self.trading_view
        )
        self.algorithm_coordinator = AlgorithmCoordinator(
            self.data_provider,
            self.trading_view,
            self.pattern_detector,
            self.trade_manager
        )
        
        # Initialize Telegram handler with signal callback
        self.telegram_handler = TelegramHandler(
            signal_callback=self._handle_signal
        )
        
        self.is_running = False
        logger.info("✅ Trading bot initialized successfully")
    
    def _validate_config(self) -> bool:
        """
        Validate the bot configuration.
        
        Returns:
            bool: True if configuration is valid, False otherwise
        """
        required_fields = [
            'TELEGRAM_BOT_TOKEN',
            'ADMIN_CHAT_ID',
            'EXCHANGE',
            'API_KEY',
            'API_SECRET'
        ]
        
        missing_fields = []
        for field in required_fields:
            if not hasattr(Config, field) or not getattr(Config, field):
                missing_fields.append(field)
        
        if missing_fields:
            logger.error(f"❌ Missing required configuration fields: {missing_fields}")
            return False
        
        logger.info("✅ Configuration validation passed")
        return True
    
    async def _handle_signal(self, signal: Signal) -> None:
        """
        Handle incoming trading signals.
        
        Args:
            signal: The trading signal to process
        """
        try:
            logger.info(f"📡 Processing signal: {signal.ticker} {signal.signal_type.value} @ {signal.level_price}")
            
            # Process signal through algorithm coordinator
            success = await self.algorithm_coordinator.handle_signal(signal)
            
            if success:
                logger.info(f"✅ Signal processed successfully: {signal.ticker}")
            else:
                logger.warning(f"⚠️ Signal processing completed with warnings: {signal.ticker}")
                
        except Exception as e:
            logger.error(f"❌ Error processing signal {signal.ticker}: {e}")
    
    async def start(self) -> None:
        """Start the trading bot."""
        logger.info("🚀 Starting Quantum Trading Bot...")
        logger.info(f"📊 Bot configuration:")
        logger.info(f"   Exchange: {Config.EXCHANGE}")
        logger.info(f"   Testnet: {Config.TESTNET}")
        logger.info(f"   Admin Chat ID: {Config.ADMIN_CHAT_ID}")
        logger.info(f"   Algorithm 1 Enabled: {Config.ALGORITHM_1_ENABLED}")
        logger.info(f"   Algorithm 2 Enabled: {Config.ALGORITHM_2_ENABLED}")
        
        try:
            self.is_running = True
            
            # Start Telegram handler
            await self.telegram_handler.start()
            logger.info("✅ Trading bot started successfully")
            
            # Keep the bot running
            while self.is_running:
                await asyncio.sleep(1)
                
        except Exception as e:
            logger.error(f"❌ Error starting bot: {e}")
            raise
    
    async def stop(self) -> None:
        """Stop the trading bot gracefully."""
        logger.info("🛑 Stopping Quantum Trading Bot...")
        
        self.is_running = False
        
        try:
            # Stop Telegram handler
            await self.telegram_handler.stop()
            logger.info("✅ Trading bot stopped successfully")
            
        except Exception as e:
            logger.error(f"❌ Error stopping bot: {e}")


def setup_signal_handlers(bot: TradingBot) -> None:
    """
    Setup signal handlers for graceful shutdown.
    
    Args:
        bot: The trading bot instance
    """
    def signal_handler(signum: int, frame) -> None:
        logger.info(f"📶 Received signal {signum}. Initiating graceful shutdown...")
        asyncio.create_task(bot.stop())
    
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)


async def main() -> None:
    """Main entry point for the trading bot."""
    try:
        # Print startup banner
        print("=" * 60)
        print("🤖 QUANTUM TRADING BOT")
        print("=" * 60)
        print(f"⏰ Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"🐍 Python: {sys.version}")
        print(f"📁 Working directory: {os.getcwd()}")
        print("=" * 60)
        
        # Initialize and start bot
        bot = TradingBot()
        setup_signal_handlers(bot)
        
        await bot.start()
        
    except KeyboardInterrupt:
        logger.info("⚠️ Bot interrupted by user")
    except Exception as e:
        logger.error(f"❌ Fatal error: {e}")
        sys.exit(1)
    finally:
        logger.info("👋 Quantum Trading Bot shutdown complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\n⚠️ Bot interrupted by user")
    except Exception as e:
        print(f"\n❌ Critical error: {e}")
        sys.exit(1)