import logging
import math
from typing import List, Dict, Optional
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)

def calculate_percentage_change(old_value: float, new_value: float) -> float:
    """Рассчитывает процентное изменение"""
    if old_value == 0:
        return 0
    return ((new_value - old_value) / old_value) * 100

def calculate_atr(candlestick_data: List[Dict], period: int = 14) -> List[float]:
    """Рассчитывает Average True Range (ATR)"""
    try:
        if len(candlestick_data) < period + 1:
            return []
            
        true_ranges = []
        for i in range(1, len(candlestick_data)):
            high = candlestick_data[i]['high']
            low = candlestick_data[i]['low']
            prev_close = candlestick_data[i-1]['close']
            
            tr1 = high - low
            tr2 = abs(high - prev_close)
            tr3 = abs(low - prev_close)
            
            true_range = max(tr1, tr2, tr3)
            true_ranges.append(true_range)
        
        # Рассчитываем скользящее среднее
        atr_values = []
        for i in range(period, len(true_ranges) + 1):
            atr = sum(true_ranges[i-period:i]) / period
            atr_values.append(atr)
            
        return atr_values
        
    except Exception as e:
        logger.error(f"Ошибка расчета ATR: {e}")
        return []

def detect_volume_spike(volume_data: List[float], threshold: float = 2.0) -> bool:
    """Обнаруживает всплеск объема"""
    try:
        if len(volume_data) < 10:
            return False
            
        current_volume = volume_data[-1]
        avg_volume = sum(volume_data[-10:-1]) / 9
        
        return current_volume > avg_volume * threshold
        
    except Exception as e:
        logger.error(f"Ошибка обнаружения всплеска объема: {e}")
        return False

def calculate_support_resistance_levels(candlestick_data: List[Dict], 
                                      lookback_periods: int = 20) -> Dict:
    """Рассчитывает уровни поддержки и сопротивления"""
    try:
        if len(candlestick_data) < lookback_periods:
            return {'support': [], 'resistance': []}
            
        highs = [candle['high'] for candle in candlestick_data[-lookback_periods:]]
        lows = [candle['low'] for candle in candlestick_data[-lookback_periods:]]
        
        # Находим локальные максимумы и минимумы
        resistance_levels = []
        support_levels = []
        
        for i in range(1, len(highs) - 1):
            if highs[i] > highs[i-1] and highs[i] > highs[i+1]:
                resistance_levels.append(highs[i])
                
        for i in range(1, len(lows) - 1):
            if lows[i] < lows[i-1] and lows[i] < lows[i+1]:
                support_levels.append(lows[i])
        
        return {
            'support': sorted(support_levels),
            'resistance': sorted(resistance_levels)
        }
        
    except Exception as e:
        logger.error(f"Ошибка расчета уровней поддержки/сопротивления: {e}")
        return {'support': [], 'resistance': []}

def is_price_near_level(price: float, level: float, tolerance: float = 0.02) -> bool:
    """Проверяет, находится ли цена рядом с уровнем"""
    if level == 0:
        return False
    distance = abs(price - level) / level
    return distance <= tolerance

def calculate_risk_reward_ratio(entry_price: float, stop_loss: float, take_profit: float) -> float:
    """Рассчитывает соотношение риск/прибыль"""
    try:
        risk = abs(entry_price - stop_loss)
        reward = abs(take_profit - entry_price)
        
        if risk == 0:
            return 0
            
        return reward / risk
        
    except Exception as e:
        logger.error(f"Ошибка расчета соотношения риск/прибыль: {e}")
        return 0

def format_price(price: float, precision: int = 8) -> str:
    """Форматирует цену с заданной точностью"""
    try:
        return f"{price:.{precision}f}"
    except Exception as e:
        logger.error(f"Ошибка форматирования цены: {e}")
        return str(price)

def format_percentage(value: float) -> str:
    """Форматирует процентное значение"""
    try:
        return f"{value:.2f}%"
    except Exception as e:
        logger.error(f"Ошибка форматирования процента: {e}")
        return str(value)

def calculate_position_size(account_balance: float, risk_percentage: float, 
                          entry_price: float, stop_loss: float) -> float:
    """Рассчитывает размер позиции на основе риска"""
    try:
        if entry_price == stop_loss:
            return 0
            
        risk_amount = account_balance * (risk_percentage / 100)
        price_difference = abs(entry_price - stop_loss)
        
        if price_difference == 0:
            return 0
            
        position_size = risk_amount / price_difference
        return position_size
        
    except Exception as e:
        logger.error(f"Ошибка расчета размера позиции: {e}")
        return 0

def is_market_hours() -> bool:
    """Проверяет, работают ли рынки (упрощенная проверка)"""
    try:
        # Криптовалютные рынки работают 24/7
        return True
    except Exception as e:
        logger.error(f"Ошибка проверки часов работы рынка: {e}")
        return True

def calculate_time_difference(time1: datetime, time2: datetime) -> timedelta:
    """Рассчитывает разность времени"""
    try:
        return abs(time1 - time2)
    except Exception as e:
        logger.error(f"Ошибка расчета разности времени: {e}")
        return timedelta(0)

def is_valid_symbol(symbol: str) -> bool:
    """Проверяет валидность символа"""
    try:
        # Простая проверка - символ должен содержать буквы и цифры
        if not symbol or len(symbol) < 2:
            return False
            
        # Проверяем, что символ содержит только допустимые символы
        allowed_chars = set('ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789/')
        return all(char in allowed_chars for char in symbol.upper())
        
    except Exception as e:
        logger.error(f"Ошибка проверки валидности символа: {e}")
        return False

def round_to_precision(value: float, precision: int) -> float:
    """Округляет значение до заданной точности"""
    try:
        factor = 10 ** precision
        return math.floor(value * factor) / factor
    except Exception as e:
        logger.error(f"Ошибка округления значения: {e}")
        return value 