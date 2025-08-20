import webbrowser
import logging
from typing import Optional
from urllib.parse import quote
from models import Signal, SignalType

logger = logging.getLogger(__name__)

class TradingViewIntegration:
    def __init__(self):
        self.base_url = "https://www.tradingview.com/chart/"
        
    def open_chart(self, signal: Signal, timeframe: Optional[str] = None):
        """Открывает график в TradingView с указанными параметрами"""
        try:
            # Используем таймфрейм из сигнала или переданный параметр
            if timeframe is None:
                timeframe = self._convert_timeframe_to_tv(signal.timeframe)
            
            # Формируем URL для TradingView
            symbol = self._format_symbol(signal.ticker)
            url = self._build_chart_url(symbol, timeframe, signal)
            
            logger.info(f"🔗 Формирование URL для TradingView: {url}")
            
            # Открываем браузер с принудительным открытием
            success = webbrowser.open(url, new=2, autoraise=True)
            
            if success:
                logger.info(f"✅ TradingView график успешно открыт для {signal.ticker} на {timeframe}")
                logger.info(f"📊 Символ: {symbol}, Уровень: {signal.level_price}, Тип: {signal.signal_type.value}")
            else:
                logger.warning(f"⚠️ Браузер может не открыться автоматически для {signal.ticker}")
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Ошибка открытия графика TradingView: {e}")
            return False
    
    def _format_symbol(self, ticker: str) -> str:
        """Форматирует тикер для TradingView"""
        # Заменяем слеши на двоеточия для пар
        if '/' in ticker:
            return ticker.replace('/', ':')
        return ticker
    
    def _convert_timeframe_to_tv(self, timeframe: str) -> str:
        """Конвертирует таймфрейм в формат TradingView"""
        timeframe_map = {
            "H1": "60",    # 1 час
            "H4": "240",   # 4 часа
            "D1": "1D",    # 1 день
            "M15": "15",   # 15 минут
            "M30": "30",   # 30 минут
            "W1": "1W",    # 1 неделя
            "MN1": "1M"    # 1 месяц
        }
        return timeframe_map.get(timeframe, "240")  # По умолчанию H4
    
    def _build_chart_url(self, symbol: str, timeframe: str, signal: Signal) -> str:
        """Строит URL для графика TradingView"""
        # Корректируем символ для TradingView
        if symbol.endswith('USDT'):
            tv_symbol = f"BINANCE:{symbol}"
        else:
            tv_symbol = symbol
        
        # Базовый URL с правильным символом
        url = f"{self.base_url}?symbol={quote(tv_symbol)}"
        
        # Добавляем таймфрейм
        url += f"&interval={timeframe}"
        
        # Добавляем индикаторы RSI и Volume
        url += "&studies_overrides=%7B%22volume.volume.color.0%22%3A%22rgba(255%2C82%2C82%2C0.8)%22%2C%22volume.volume.color.1%22%3A%22rgba(76%2C175%2C80%2C0.8)%22%7D"
        url += "&studies=RSI@tv-basicstudies"
        url += "&studies=Volume@tv-basicstudies"
        
        logger.info(f"🎯 Построен URL для TradingView: {tv_symbol} на {timeframe} с уровнем {signal.level_price}")
        
        return url
    
    def add_level_to_chart(self, symbol: str, level_price: float, level_type: str):
        """Добавляет уровень на существующий график"""
        try:
            url = f"{self.base_url}?symbol={quote(symbol)}&shape=horizontal_line&price={level_price}&text={level_type}"
            webbrowser.open(url)
            
            logger.info(f"Добавлен уровень {level_type} на {level_price} для {symbol}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка добавления уровня: {e}")
            return False
    
    def open_chart_with_indicators(self, symbol: str, timeframe: str = "1h"):
        """Открывает график с RSI и объемами"""
        try:
            formatted_symbol = self._format_symbol(symbol)
            url = f"{self.base_url}?symbol={quote(formatted_symbol)}&interval={timeframe}"
            url += "&studies=RSI@tv-basicstudies-26"  # RSI
            url += "&studies=Volume@tv-basicstudies-9"  # Volume
            
            webbrowser.open(url)
            
            logger.info(f"Открыт график с индикаторами для {symbol}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка открытия графика с индикаторами: {e}")
            return False 