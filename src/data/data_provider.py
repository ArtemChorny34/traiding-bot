import ccxt
import logging
import pandas as pd
import numpy as np
from typing import List, Optional, Dict
from datetime import datetime, timedelta
import ta
from config import Config

logger = logging.getLogger(__name__)

class DataProvider:
    def __init__(self):
        self.exchange = self._initialize_exchange()
        
    def _initialize_exchange(self):
        """Инициализирует подключение к бирже"""
        try:
            # Проверяем, есть ли API ключи
            if not Config.API_KEY or not Config.API_SECRET:
                logger.warning("API ключи не указаны. Бот будет работать в демо-режиме без подключения к бирже.")
                return None
                
            exchange_class = getattr(ccxt, Config.EXCHANGE)
            
            exchange_config = {
                'apiKey': Config.API_KEY,
                'secret': Config.API_SECRET,
                'sandbox': Config.TESTNET,
                'enableRateLimit': True,
            }
            
            if Config.TESTNET:
                exchange_config['sandbox'] = True
                
            exchange = exchange_class(exchange_config)
            
            # Загружаем рынки
            exchange.load_markets()
            
            logger.info(f"Подключение к {Config.EXCHANGE} установлено")
            return exchange
            
        except Exception as e:
            logger.error(f"Ошибка инициализации биржи: {e}")
            logger.warning("Бот будет работать в демо-режиме без подключения к бирже.")
            return None
    
    def get_ohlcv(self, symbol: str, timeframe: str = '1h', limit: int = 100) -> List[Dict]:
        """Получает OHLCV данные"""
        try:
            if self.exchange is None:
                logger.warning("Биржа не подключена. Возвращаем пустые данные.")
                return []
                
            # Приводим символ к формату биржи
            formatted_symbol = self._format_symbol(symbol)
            
            # Получаем данные
            ohlcv = self.exchange.fetch_ohlcv(formatted_symbol, timeframe, limit=limit)
            
            # Преобразуем в нужный формат
            candlestick_data = []
            for candle in ohlcv:
                candlestick_data.append({
                    'timestamp': datetime.fromtimestamp(candle[0] / 1000),
                    'open': float(candle[1]),
                    'high': float(candle[2]),
                    'low': float(candle[3]),
                    'close': float(candle[4]),
                    'volume': float(candle[5])
                })
                
            logger.debug(f"Получено {len(candlestick_data)} свечей для {symbol}")
            return candlestick_data
            
        except Exception as e:
            logger.error(f"Ошибка получения OHLCV данных для {symbol}: {e}")
            return []
    
    def get_current_price(self, symbol: str) -> Optional[float]:
        """Получает текущую цену"""
        try:
            if self.exchange is None:
                logger.warning("Биржа не подключена. Возвращаем None для цены.")
                return None
                
            formatted_symbol = self._format_symbol(symbol)
            ticker = self.exchange.fetch_ticker(formatted_symbol)
            return float(ticker['last'])
            
        except Exception as e:
            logger.error(f"Ошибка получения текущей цены для {symbol}: {e}")
            return None
    
    def calculate_rsi(self, candlestick_data: List[Dict], period: int = 14) -> List[float]:
        """Рассчитывает RSI"""
        try:
            if len(candlestick_data) < period + 1:
                return []
                
            # Создаем DataFrame
            df = pd.DataFrame(candlestick_data)
            df['close'] = pd.to_numeric(df['close'])
            
            # Рассчитываем RSI
            rsi = ta.momentum.RSIIndicator(df['close'], window=period)
            rsi_values = rsi.rsi().tolist()
            
            # Убираем NaN значения
            rsi_values = [value for value in rsi_values if not pd.isna(value)]
            
            return rsi_values
            
        except Exception as e:
            logger.error(f"Ошибка расчета RSI: {e}")
            return []
    
    def get_volume_data(self, candlestick_data: List[Dict]) -> List[float]:
        """Получает данные по объему"""
        try:
            return [float(candle['volume']) for candle in candlestick_data]
        except Exception as e:
            logger.error(f"Ошибка получения данных объема: {e}")
            return []
    
    def get_balance(self, currency: str = 'USDT') -> Optional[float]:
        """Получает баланс по валюте"""
        try:
            if self.exchange is None:
                logger.warning("Биржа не подключена. Возвращаем 0 для баланса.")
                return 0.0
                
            balance = self.exchange.fetch_balance()
            return float(balance.get(currency, {}).get('free', 0))
            
        except Exception as e:
            logger.error(f"Ошибка получения баланса {currency}: {e}")
            return None
    
    def get_account_info(self) -> Dict:
        """Получает информацию об аккаунте"""
        try:
            if self.exchange is None:
                logger.warning("Биржа не подключена. Возвращаем пустой словарь для информации об аккаунте.")
                return {}
                
            return self.exchange.fetch_balance()
        except Exception as e:
            logger.error(f"Ошибка получения информации об аккаунте: {e}")
            return {}
    
    def _format_symbol(self, symbol: str) -> str:
        """Форматирует символ для биржи"""
        if self.exchange is None:
            # В демо-режиме просто форматируем символ
            return symbol.replace('/', '').upper()
            
        # Убираем слеши и приводим к верхнему регистру
        formatted = symbol.replace('/', '').upper()
        
        # Проверяем, существует ли символ на бирже
        if formatted in self.exchange.markets:
            return formatted
        else:
            # Пробуем альтернативные форматы
            alternatives = [
                symbol.upper(),
                symbol.replace('/', ':').upper(),
                symbol.replace('/', '').upper()
            ]
            
            for alt in alternatives:
                if alt in self.exchange.markets:
                    return alt
                    
            # Если ничего не найдено, возвращаем исходный
            logger.warning(f"Символ {symbol} не найден на бирже, используем как есть")
            return symbol.upper()
    
    def get_market_info(self, symbol: str) -> Optional[Dict]:
        """Получает информацию о рынке"""
        try:
            if self.exchange is None:
                logger.warning("Биржа не подключена. Возвращаем None для информации о рынке.")
                return None
                
            formatted_symbol = self._format_symbol(symbol)
            return self.exchange.markets.get(formatted_symbol)
        except Exception as e:
            logger.error(f"Ошибка получения информации о рынке {symbol}: {e}")
            return None
    
    def get_ticker_info(self, symbol: str) -> Optional[Dict]:
        """Получает информацию о тикере"""
        try:
            if self.exchange is None:
                logger.warning("Биржа не подключена. Возвращаем None для информации о тикере.")
                return None
                
            formatted_symbol = self._format_symbol(symbol)
            return self.exchange.fetch_ticker(formatted_symbol)
        except Exception as e:
            logger.error(f"Ошибка получения информации о тикере {symbol}: {e}")
            return None
    
    def is_market_open(self, symbol: str) -> bool:
        """Проверяет, открыт ли рынок"""
        try:
            market_info = self.get_market_info(symbol)
            if market_info:
                return market_info.get('active', True)
            return True
        except Exception as e:
            logger.error(f"Ошибка проверки статуса рынка {symbol}: {e}")
            return True
    
    def get_min_order_size(self, symbol: str) -> Optional[float]:
        """Получает минимальный размер ордера"""
        try:
            market_info = self.get_market_info(symbol)
            if market_info and 'limits' in market_info:
                return market_info['limits']['amount']['min']
            return None
        except Exception as e:
            logger.error(f"Ошибка получения минимального размера ордера для {symbol}: {e}")
            return None
    
    def get_price_precision(self, symbol: str) -> int:
        """Получает точность цены"""
        try:
            market_info = self.get_market_info(symbol)
            if market_info and 'precision' in market_info:
                return market_info['precision']['price']
            return 8  # По умолчанию
        except Exception as e:
            logger.error(f"Ошибка получения точности цены для {symbol}: {e}")
            return 8 