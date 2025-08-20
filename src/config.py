import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    # Telegram settings
    TELEGRAM_BOT_TOKEN = os.getenv('TELEGRAM_BOT_TOKEN')
    ADMIN_CHAT_ID = os.getenv('ADMIN_CHAT_ID')
    
    # Trading settings
    EXCHANGE = os.getenv('EXCHANGE', 'binance')
    API_KEY = os.getenv('API_KEY')
    API_SECRET = os.getenv('API_SECRET')
    TESTNET = os.getenv('TESTNET', 'true').lower() == 'true'
    
    # Strategy settings
    ALGORITHM_1_ENABLED = os.getenv('ALGORITHM_1_ENABLED', 'true').lower() == 'true'  # Алгоритм 1 (около уровня)
    ALGORITHM_2_ENABLED = os.getenv('ALGORITHM_2_ENABLED', 'true').lower() == 'true'  # Алгоритм 2 (движение к уровню)
    
    # Risk management
    MAX_OPEN_TRADES = int(os.getenv('MAX_OPEN_TRADES', 3))  # Максимум сделок
    MAX_OPEN_CHARTS = int(os.getenv('MAX_OPEN_CHARTS', 5))  # Максимум графиков
    RISK_PER_TRADE = float(os.getenv('RISK_PER_TRADE', 0.02))  # 2% от депозита
    
    # Pattern settings (Algorithm 1)
    PATTERN_1_ENABLED = os.getenv('PATTERN_1_ENABLED', 'true').lower() == 'true'  # Отбой
    PATTERN_2_ENABLED = os.getenv('PATTERN_2_ENABLED', 'true').lower() == 'true'  # Пробой
    PATTERN_3_ENABLED = os.getenv('PATTERN_3_ENABLED', 'true').lower() == 'true'  # Ложный пробой
    
    # RSI settings
    RSI_PERIOD = int(os.getenv('RSI_PERIOD', 14))
    RSI_OVERBOUGHT = int(os.getenv('RSI_OVERBOUGHT', 70))
    RSI_OVERSOLD = int(os.getenv('RSI_OVERSOLD', 30))
    RSI_BREAKEVEN_OVERBOUGHT = int(os.getenv('RSI_BREAKEVEN_OVERBOUGHT', 40))  # RSI для безубытка (сопротивление)
    RSI_BREAKEVEN_OVERSOLD = int(os.getenv('RSI_BREAKEVEN_OVERSOLD', 60))  # RSI для безубытка (поддержка)
    
    # Timeframe settings
    DEFAULT_TIMEFRAME = os.getenv('DEFAULT_TIMEFRAME', '1h')
    
    # Chart monitoring settings (Algorithm 1)
    MAX_WAIT_TIME = int(os.getenv('MAX_WAIT_TIME', 24))  # часы ожидания паттерна
    PRICE_DISTANCE_THRESHOLD = float(os.getenv('PRICE_DISTANCE_THRESHOLD', 0.05))  # 5% удаления от уровня
    
    # Take profit and stop loss settings
    DEFAULT_TP_MULTIPLIER = float(os.getenv('DEFAULT_TP_MULTIPLIER', 2.0))
    BREAKEVEN_PERCENTAGE = float(os.getenv('BREAKEVEN_PERCENTAGE', 0.60))  # 60% прохода к цели для безубытка
    
    # Pattern 2 settings (пробой)
    BREAKOUT_CANDLES_COUNT = int(os.getenv('BREAKOUT_CANDLES_COUNT', 2))  # Количество свечей для закрепления
    BREAKOUT_DISTANCE_PERCENTAGE = float(os.getenv('BREAKOUT_DISTANCE_PERCENTAGE', 0.02))  # 2% расстояние от уровня
    RETURN_TO_LEVEL_TOLERANCE = float(os.getenv('RETURN_TO_LEVEL_TOLERANCE', 0.01))  # 1% допуск недобития до уровня
    
    # Pattern 3 settings (ложный пробой)
    FALSE_BREAKOUT_IMPULSE_THRESHOLD = float(os.getenv('FALSE_BREAKOUT_IMPULSE_THRESHOLD', 2.0))  # Множитель для определения импульса
    FALSE_BREAKOUT_STOP_THRESHOLD = float(os.getenv('FALSE_BREAKOUT_STOP_THRESHOLD', 0.5))  # Порог остановки импульса
    
    # Breakeven settings
    BREAKEVEN_ENABLED = os.getenv('BREAKEVEN_ENABLED', 'true').lower() == 'true'  # Включение безубытка
    
    # Entry settings
    ENTRY_DELAY_CANDLES = int(os.getenv('ENTRY_DELAY_CANDLES', 1))  # Вход на следующей свече
    
    # Impulse detection
    IMPULSE_THRESHOLD = float(os.getenv('IMPULSE_THRESHOLD', 1.5))  # Множитель для определения импульса
    
    # Divergence settings
    DIVERGENCE_ENABLED = os.getenv('DIVERGENCE_ENABLED', 'true').lower() == 'true'  # Включение дивергенции
    
    # Liquidity settings
    MIN_VOLUME_24H = float(os.getenv('MIN_VOLUME_24H', 1000000))  # Минимальный объем 24ч в USDT
    MAX_SPREAD_PERCENTAGE = float(os.getenv('MAX_SPREAD_PERCENTAGE', 0.5))  # Максимальный спред в %
    LIQUIDITY_CHECK_ENABLED = os.getenv('LIQUIDITY_CHECK_ENABLED', 'true').lower() == 'true'
    
    # Algorithm coordination settings
    NEAR_LEVEL_THRESHOLD = float(os.getenv('NEAR_LEVEL_THRESHOLD', 2.0))  # 2% - порог "близко к уровню"
    LEVEL_MONITORING_DURATION = int(os.getenv('LEVEL_MONITORING_DURATION', 7200))  # 2 часа мониторинга уровня
    APPROACH_MONITORING_DURATION = int(os.getenv('APPROACH_MONITORING_DURATION', 86400))  # 24 часа мониторинга движения 