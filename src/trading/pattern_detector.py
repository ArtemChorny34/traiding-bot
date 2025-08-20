import logging
import numpy as np
from typing import List, Optional, Tuple
from datetime import datetime
from models import Pattern, PatternType, SignalType, Chart, DivergenceInfo
from config import Config

logger = logging.getLogger(__name__)

class PatternDetector:
    def __init__(self):
        self.rsi_period = Config.RSI_PERIOD
        self.rsi_overbought = Config.RSI_OVERBOUGHT
        self.rsi_oversold = Config.RSI_OVERSOLD
        
    def detect_patterns(self, chart: Chart) -> List[Pattern]:
        """Обнаруживает паттерны для алгоритма 1 (сигналы около уровня)"""
        patterns = []
        
        if len(chart.candlestick_data) < 5 or len(chart.rsi_values) < self.rsi_period:
            return patterns
            
        # Получаем последние свечи
        current_candle = chart.candlestick_data[-1]
        prev_candle = chart.candlestick_data[-2]
        prev_prev_candle = chart.candlestick_data[-3]
        
        current_rsi = chart.rsi_values[-1] if chart.rsi_values else 50
        
        # Проверяем каждый паттерн
        if Config.PATTERN_1_ENABLED:
            pattern = self._detect_rejection_pattern(chart, current_candle, prev_candle, current_rsi)
            if pattern:
                patterns.append(pattern)
                
        if Config.PATTERN_2_ENABLED:
            pattern = self._detect_breakout_pattern(chart, current_candle, prev_candle, current_rsi)
            if pattern:
                patterns.append(pattern)
                
        if Config.PATTERN_3_ENABLED:
            pattern = self._detect_false_breakout_pattern(chart, current_candle, prev_candle, prev_prev_candle, current_rsi)
            if pattern:
                patterns.append(pattern)
                
        return patterns
    
    def _detect_rejection_pattern(self, chart: Chart, current_candle: dict, prev_candle: dict, current_rsi: float) -> Optional[Pattern]:
        """Обнаруживает паттерн на отбой (Паттерн №1)"""
        try:
            # Проверяем, что тело свечи касается уровня
            if not self._is_candle_touching_level(current_candle, chart.level_price):
                return None
                
            # Проверяем на пинбар или свечу поглощения
            is_pinbar = self._is_pinbar(current_candle)
            is_engulfing = self._is_engulfing_candle(current_candle, prev_candle)
            
            if not (is_pinbar or is_engulfing):
                return None
                
            # Проверяем импульсный подход к уровню
            impulse_detected = self._is_impulsive_approach(chart)
            if not impulse_detected:
                return None
                
            # Проверяем RSI условия
            rsi_condition_met = self._check_rsi_conditions_rejection(current_rsi, chart.signal.signal_type)
            if not rsi_condition_met:
                return None
                
            # Проверяем дивергенцию (если включена)
            divergence_detected = False
            if Config.DIVERGENCE_ENABLED:
                divergence_detected = self._detect_divergence(chart)
                
            # Определяем направление входа
            if chart.signal.signal_type == SignalType.SUPPORT:
                # Поддержка - вход на покупку
                entry_price = current_candle['close']
                stop_loss = current_candle['low'] - (current_candle['high'] - current_candle['low']) * 0.1
                take_profit = entry_price + (entry_price - stop_loss) * Config.DEFAULT_TP_MULTIPLIER
            else:  # RESISTANCE
                # Сопротивление - вход на продажу
                entry_price = current_candle['close']
                stop_loss = current_candle['high'] + (current_candle['high'] - current_candle['low']) * 0.1
                take_profit = entry_price - (stop_loss - entry_price) * Config.DEFAULT_TP_MULTIPLIER
                
            return Pattern(
                pattern_type=PatternType.REJECTION,
                detected_at=current_candle.get('timestamp', datetime.now()),
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                rsi_value=current_rsi,
                volume_spike=self._is_volume_spike(current_candle),
                candlestick_data=current_candle,
                signal_candle_index=len(chart.candlestick_data) - 1,
                impulse_detected=impulse_detected,
                divergence_detected=divergence_detected
            )
            
        except Exception as e:
            logger.error(f"Ошибка обнаружения паттерна отбоя: {e}")
            return None
    
    def _detect_breakout_pattern(self, chart: Chart, current_candle: dict, prev_candle: dict, current_rsi: float) -> Optional[Pattern]:
        """Обнаруживает паттерн на пробой (Паттерн №2)"""
        try:
            # Проверяем, был ли пробой уровня
            breakout_info = self._analyze_breakout(chart)
            if not breakout_info.breakout_confirmed:
                return None
                
            # Проверяем возврат к уровню (с допуском недобития)
            if not self._is_price_returning_to_level_with_tolerance(current_candle, chart.level_price):
                return None
                
            # Проверяем паттерн входа (пинбар или поглощение)
            if not self._is_entry_pattern(current_candle, prev_candle):
                return None
                
            # Проверяем, что возврат одной волной
            if not breakout_info.is_single_wave:
                return None
                
            # Определяем параметры входа
            if chart.signal.signal_type == SignalType.SUPPORT:
                # Пробой поддержки - вход на продажу
                entry_price = current_candle['close']
                stop_loss = current_candle['high'] + (current_candle['high'] - current_candle['low']) * 0.1
                # Тейк-профит на экстремуме пробоя
                take_profit = self._find_breakout_extreme(chart, breakout_info, is_support=True)
            else:  # RESISTANCE
                # Пробой сопротивления - вход на покупку
                entry_price = current_candle['close']
                stop_loss = current_candle['low'] - (current_candle['high'] - current_candle['low']) * 0.1
                # Тейк-профит на экстремуме пробоя
                take_profit = self._find_breakout_extreme(chart, breakout_info, is_support=False)
                
            return Pattern(
                pattern_type=PatternType.BREAKOUT,
                detected_at=current_candle.get('timestamp', datetime.now()),
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                rsi_value=current_rsi,
                volume_spike=self._is_volume_spike(current_candle),
                candlestick_data=current_candle,
                signal_candle_index=len(chart.candlestick_data) - 1
            )
            
        except Exception as e:
            logger.error(f"Ошибка обнаружения паттерна пробоя: {e}")
            return None
    
    def _detect_false_breakout_pattern(self, chart: Chart, current_candle: dict, prev_candle: dict, prev_prev_candle: dict, current_rsi: float) -> Optional[Pattern]:
        """Обнаруживает паттерн ложного пробоя (Паттерн №3)"""
        try:
            # Проверяем, был ли резкий импульс
            if not self._is_sharp_impulse_false_breakout(prev_prev_candle, prev_candle):
                return None
                
            # Проверяем, что импульс пробил уровень
            if not self._is_level_breached(prev_candle, chart.level_price, chart.signal.signal_type):
                return None
                
            # Проверяем остановку импульса
            if not self._is_momentum_stopped_false_breakout(current_candle, prev_candle):
                return None
                
            # Проверяем пинбар в противоположную сторону
            if not self._is_reversal_pinbar(current_candle, chart.signal.signal_type):
                return None
                
            # Определяем параметры входа (в противоположную сторону)
            if chart.signal.signal_type == SignalType.SUPPORT:
                # Ложный пробой поддержки - вход на покупку
                entry_price = current_candle['close']
                stop_loss = current_candle['low'] - (current_candle['high'] - current_candle['low']) * 0.1
                # Тейк-профит на уровне
                take_profit = chart.level_price + (chart.level_price * 0.01)  # Немного выше уровня
            else:  # RESISTANCE
                # Ложный пробой сопротивления - вход на продажу
                entry_price = current_candle['close']
                stop_loss = current_candle['high'] + (current_candle['high'] - current_candle['low']) * 0.1
                # Тейк-профит на уровне
                take_profit = chart.level_price - (chart.level_price * 0.01)  # Немного ниже уровня
                
            return Pattern(
                pattern_type=PatternType.FALSE_BREAKOUT,
                detected_at=current_candle.get('timestamp', datetime.now()),
                entry_price=entry_price,
                stop_loss=stop_loss,
                take_profit=take_profit,
                rsi_value=current_rsi,
                volume_spike=self._is_volume_spike(current_candle),
                candlestick_data=current_candle,
                signal_candle_index=len(chart.candlestick_data) - 1
            )
            
        except Exception as e:
            logger.error(f"Ошибка обнаружения паттерна ложного пробоя: {e}")
            return None
    
    def _is_candle_touching_level(self, candle: dict, level_price: float) -> bool:
        """Проверяет, касается ли свеча уровня"""
        return (candle['low'] <= level_price <= candle['high'])
    
    def _is_pinbar(self, candle: dict) -> bool:
        """Проверяет, является ли свеча пинбаром"""
        body_size = abs(candle['close'] - candle['open'])
        total_range = candle['high'] - candle['low']
        
        if total_range == 0:
            return False
            
        body_ratio = body_size / total_range
        return body_ratio < 0.3  # Тело составляет менее 30% от общего диапазона
    
    def _is_engulfing_candle(self, current: dict, prev: dict) -> bool:
        """Проверяет, является ли свеча поглощающей"""
        current_body = abs(current['close'] - current['open'])
        prev_body = abs(prev['close'] - prev['open'])
        
        return current_body > prev_body * 1.5
    
    def _is_impulsive_approach(self, chart: Chart) -> bool:
        """Проверяет импульсный подход к уровню"""
        if len(chart.candlestick_data) < 3:
            return False
            
        # Проверяем последние 3 свечи на импульсность
        recent_candles = chart.candlestick_data[-3:]
        total_range = sum(candle['high'] - candle['low'] for candle in recent_candles)
        avg_range = total_range / 3
        
        # Сравниваем с предыдущими свечами
        if len(chart.candlestick_data) >= 6:
            previous_candles = chart.candlestick_data[-6:-3]
            prev_total_range = sum(candle['high'] - candle['low'] for candle in previous_candles)
            prev_avg_range = prev_total_range / 3
            
            return avg_range > prev_avg_range * Config.IMPULSE_THRESHOLD
        
        return True
    
    def _check_rsi_conditions_rejection(self, rsi: float, signal_type: SignalType) -> bool:
        """Проверяет условия RSI для паттерна отбоя"""
        if signal_type == SignalType.SUPPORT:
            return rsi <= self.rsi_oversold  # Перепроданность для поддержки
        else:  # RESISTANCE
            return rsi >= self.rsi_overbought  # Перекупленность для сопротивления
    
    def _detect_divergence(self, chart: Chart) -> bool:
        """Обнаруживает дивергенцию цены с RSI"""
        if len(chart.candlestick_data) < 10 or len(chart.rsi_values) < 10:
            return False
            
        # Ищем последние максимумы и минимумы
        price_highs = []
        price_lows = []
        rsi_highs = []
        rsi_lows = []
        
        for i in range(len(chart.candlestick_data) - 10, len(chart.candlestick_data)):
            if i > 0 and i < len(chart.candlestick_data) - 1:
                # Максимум
                if (chart.candlestick_data[i]['high'] > chart.candlestick_data[i-1]['high'] and 
                    chart.candlestick_data[i]['high'] > chart.candlestick_data[i+1]['high']):
                    price_highs.append(chart.candlestick_data[i]['high'])
                    rsi_highs.append(chart.rsi_values[i])
                    
                # Минимум
                if (chart.candlestick_data[i]['low'] < chart.candlestick_data[i-1]['low'] and 
                    chart.candlestick_data[i]['low'] < chart.candlestick_data[i+1]['low']):
                    price_lows.append(chart.candlestick_data[i]['low'])
                    rsi_lows.append(chart.rsi_values[i])
        
        # Проверяем дивергенцию
        if len(price_highs) >= 2 and len(rsi_highs) >= 2:
            # Медвежья дивергенция: цена растет, RSI падает
            if price_highs[-1] > price_highs[-2] and rsi_highs[-1] < rsi_highs[-2]:
                return True
                
        if len(price_lows) >= 2 and len(rsi_lows) >= 2:
            # Бычья дивергенция: цена падает, RSI растет
            if price_lows[-1] < price_lows[-2] and rsi_lows[-1] > rsi_lows[-2]:
                return True
                
        return False
    
    def _is_volume_spike(self, candle: dict) -> bool:
        """Проверяет всплеск объема"""
        return candle.get('volume', 0) > 0
    
    def _analyze_breakout(self, chart: Chart):
        """Анализирует пробой уровня"""
        from models import BreakoutInfo
        
        breakout_candles = []
        return_candles = []
        
        # Ищем свечи пробоя
        for i, candle in enumerate(chart.candlestick_data[-10:]):
            if chart.signal.signal_type == SignalType.SUPPORT:
                if candle['close'] < chart.level_price:
                    breakout_candles.append(candle)
            else:  # RESISTANCE
                if candle['close'] > chart.level_price:
                    breakout_candles.append(candle)
        
        # Проверяем закрепление
        breakout_confirmed = len(breakout_candles) >= Config.BREAKOUT_CANDLES_COUNT
        
        # Ищем возврат к уровню
        current_candle = chart.candlestick_data[-1]
        if self._is_price_returning_to_level_with_tolerance(current_candle, chart.level_price):
            return_candles.append(current_candle)
        
        # Проверяем, что возврат одной волной
        is_single_wave = self._is_single_wave_return(chart)
        
        # Рассчитываем расстояние пробоя
        breakout_distance = 0.0
        if breakout_candles:
            if chart.signal.signal_type == SignalType.SUPPORT:
                breakout_distance = (chart.level_price - min(c['close'] for c in breakout_candles)) / chart.level_price
            else:
                breakout_distance = (max(c['close'] for c in breakout_candles) - chart.level_price) / chart.level_price
        
        return BreakoutInfo(
            breakout_candles=breakout_candles,
            breakout_confirmed=breakout_confirmed,
            return_candles=return_candles,
            is_single_wave=is_single_wave,
            breakout_distance=breakout_distance
        )
    
    def _is_price_returning_to_level_with_tolerance(self, candle: dict, level_price: float) -> bool:
        """Проверяет возврат цены к уровню с допуском недобития"""
        distance = abs(candle['close'] - level_price) / level_price
        return distance <= Config.RETURN_TO_LEVEL_TOLERANCE
    
    def _is_entry_pattern(self, current: dict, prev: dict) -> bool:
        """Проверяет паттерн входа"""
        return self._is_pinbar(current) or self._is_engulfing_candle(current, prev)
    
    def _find_breakout_extreme(self, chart: Chart, breakout_info, is_support: bool) -> float:
        """Находит экстремум пробоя для тейк-профита"""
        if not breakout_info.breakout_candles:
            return chart.level_price
            
        if is_support:
            # Для пробоя поддержки ищем минимальную цену
            extreme_price = min(candle['low'] for candle in breakout_info.breakout_candles)
            # Немного ниже экстремума
            return extreme_price - (extreme_price * 0.005)
        else:
            # Для пробоя сопротивления ищем максимальную цену
            extreme_price = max(candle['high'] for candle in breakout_info.breakout_candles)
            # Немного выше экстремума
            return extreme_price + (extreme_price * 0.005)
    
    def _is_sharp_impulse_false_breakout(self, prev_prev: dict, prev: dict) -> bool:
        """Проверяет резкий импульс для ложного пробоя"""
        prev_range = prev['high'] - prev['low']
        prev_prev_range = prev_prev['high'] - prev_prev['low']
        
        return prev_range > prev_prev_range * Config.FALSE_BREAKOUT_IMPULSE_THRESHOLD
    
    def _is_level_breached(self, candle: dict, level_price: float, signal_type: SignalType) -> bool:
        """Проверяет пробой уровня"""
        if signal_type == SignalType.SUPPORT:
            return candle['close'] < level_price
        else:  # RESISTANCE
            return candle['close'] > level_price
    
    def _is_momentum_stopped_false_breakout(self, current: dict, prev: dict) -> bool:
        """Проверяет остановку импульса для ложного пробоя"""
        current_range = current['high'] - current['low']
        prev_range = prev['high'] - prev['low']
        
        return current_range < prev_range * Config.FALSE_BREAKOUT_STOP_THRESHOLD
    
    def _is_reversal_pinbar(self, candle: dict, signal_type: SignalType) -> bool:
        """Проверяет пинбар разворота"""
        if not self._is_pinbar(candle):
            return False
            
        # Проверяем направление хвоста пинбара
        upper_shadow = candle['high'] - max(candle['open'], candle['close'])
        lower_shadow = min(candle['open'], candle['close']) - candle['low']
        
        if signal_type == SignalType.SUPPORT:
            # Для поддержки ищем пинбар с верхним хвостом (медвежий)
            return upper_shadow > lower_shadow * 2
        else:  # RESISTANCE
            # Для сопротивления ищем пинбар с нижним хвостом (бычий)
            return lower_shadow > upper_shadow * 2
    
    def _is_single_wave_return(self, chart: Chart) -> bool:
        """Проверяет, является ли возврат одной волной"""
        # Упрощенная проверка - можно улучшить
        return True 