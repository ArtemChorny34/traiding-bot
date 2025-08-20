# 🤖 Quantum Trading Bot

> **Professional Telegram Trading Bot with TradingView Integration**

A sophisticated trading bot that integrates with Telegram for signal processing and TradingView for chart analysis. Supports multiple algorithms for different trading strategies with RSI-based conditional chart opening.

[![Python](https://img.shields.io/badge/python-3.8%2B-blue.svg)](https://www.python.org/downloads/)
[![License](https://img.shields.io/badge/license-MIT-green.svg)](LICENSE)
[![Code Style](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)

## ✨ Features

- 🤖 **3 Specialized Bots**: Near level signals, movement to level, notifications
- 📊 **RSI-Based Logic**: Conditional TradingView opening based on RSI zones
- 📈 **TradingView Integration**: Automated chart opening with indicators
- 🎯 **Pattern Detection**: Pinbar, engulfing, and other trading patterns
- ⚖️ **Risk Management**: Stop-loss, take-profit, and breakeven logic
- 📱 **Telegram Notifications**: Real-time updates and alerts
- 🔄 **Multiple Algorithms**: Different strategies for various market conditions
- 🛡️ **Professional Code**: Type hints, logging, error handling

## 🏗️ Architecture

```
src/
├── main.py                 # Application entry point
├── config.py              # Configuration management
├── models.py              # Data models and types
├── telegram/              # Telegram integration
│   └── handler.py
├── trading/               # Trading logic
│   ├── algorithm_coordinator.py
│   ├── chart_monitor.py
│   ├── pattern_detector.py
│   ├── trade_manager.py
│   └── trading_view_integration.py
└── data/                  # Data providers
    └── data_provider.py
```

## 🚀 Quick Start

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/your-repo/quantum-trading-bot.git
cd quantum-trading-bot

# Install dependencies
make install-dev

# Or manually:
pip install -r requirements.txt
```

### 2. Configuration

```bash
# Copy example configuration
cp config/config.env.example config.env

# Edit configuration with your API keys
nano config.env
```

Required configuration:
```bash
# Telegram Bot Token (choose one)
TELEGRAM_BOT_TOKEN=your_bot_token_here

# Admin Chat ID
ADMIN_CHAT_ID=your_chat_id

# Exchange API
EXCHANGE=bybit
API_KEY=your_api_key
API_SECRET=your_api_secret
TESTNET=true
```

### 3. Bot Selection

Choose your bot configuration:

```bash
# Bot 1: Signals near level (immediate chart opening)
make config-bot1

# Bot 2: Movement to level (RSI-conditional chart opening)
make config-bot2

# Bot 3: Notification channel
make config-bot3
```

### 4. Run the Bot

```bash
# Production mode
make run

# Development mode with debug logging
make run-dev

# Or directly:
python -m src.main
```

## 🤖 Bot Configurations

### Bot 1: Quantum2Trading_bot
- **Purpose**: Signals near level
- **Algorithm**: NEAR_LEVEL
- **Behavior**: Immediate TradingView chart opening
- **Token**: `8238899846:AAFZYNB9s5BKG28UC2BaLNUEBD1iIBYphn8`

### Bot 2: Quantum2Trading2_bot
- **Purpose**: Signals movement to level
- **Algorithm**: FAR_FROM_LEVEL
- **Behavior**: Chart opens ONLY after RSI reaches zones (≥70/≤30)
- **Token**: `7744441552:AAG7ZanCovveqyqXZAfRmiO0SOdCgvilkiA`

### Bot 3: Quantum2Rise_bot
- **Purpose**: Notification channel for Bot 2 events
- **Features**: 4 types of notifications (chart opening, trade opening, breakeven, closing)
- **Token**: `8258176531:AAHps1w2A5cKnYNLOGEaIMW1EPG7GFZpE6Y`

## 📊 Trading Algorithm

### Core Logic
1. **Signal Reception**: Parse Telegram messages for trading signals
2. **RSI Monitoring**: Track RSI levels for conditional actions
3. **Chart Opening**: Open TradingView with indicators when conditions met
4. **Pattern Detection**: Identify pinbars, engulfing candles
5. **Trade Execution**: Enter trades with proper risk management
6. **Notifications**: Send updates via Bot 3

### Entry Conditions
- ✅ Impulsive approach to level (IMPULSE_THRESHOLD=1.5)
- ✅ RSI ≥70 (resistance) or ≤30 (support) OR divergence
- ✅ Pinbar/engulfing candle touching level
- ✅ Entry on next candle with offset
- ✅ Stop-loss opposite to expected move

### Exit Strategy
- 🎯 Breakeven when RSI reaches 40 (resistance) or 60 (support)
- 🎯 Exit in impulse start zone OR when RSI crosses 30/70
- ❌ Cancel if price moves against expected direction

## 🛠️ Development

### Code Quality

```bash
# Run all quality checks
make quality

# Individual checks
make lint        # Linting with flake8
make type-check  # Type checking with mypy
make format      # Code formatting with black + isort
```

### Testing

```bash
# Run all tests
make test

# Run with coverage
make test-cov
```

### Maintenance

```bash
# Clean cache and temporary files
make clean

# Update dependencies
make deps-update
```

## 📚 Documentation

- **[Installation Guide](docs/INSTALLATION.md)** - Detailed setup instructions
- **[Configuration Guide](docs/CONFIGURATION.md)** - Bot configuration options
- **[Trading Algorithms](docs/ALGORITHMS.md)** - Algorithm documentation
- **[API Reference](docs/API.md)** - Code API documentation

## 🔧 Configuration Files

- `config/config.env.bot1` - Bot 1 configuration (near level)
- `config/config.env.bot2` - Bot 2 configuration (movement to level)
- `config/config.env.bot3` - Bot 3 configuration (notifications)
- `config/config.env.example` - Template configuration

## 📋 Requirements

- Python 3.8+
- Telegram Bot API access
- Bybit API keys (optional for demo mode)
- TradingView account (for chart integration)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with proper testing
4. Ensure code quality with `make quality`
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This software is for educational and research purposes only. Trading cryptocurrencies involves substantial risk of loss. The authors are not responsible for any financial losses incurred while using this software.

## 🆘 Support

- 📧 Email: support@tradingbot.com
- 💬 Telegram: @TradingBotSupport
- 🐛 Issues: [GitHub Issues](https://github.com/your-repo/quantum-trading-bot/issues)

---

**Made with ❤️ by the Trading Bot Team**