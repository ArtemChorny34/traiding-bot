from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List
from enum import Enum

class SignalType(Enum):
    SUPPORT = "support"
    RESISTANCE = "resistance"

class AlgorithmType(Enum):
    NEAR_LEVEL = "near_level"  # Алгоритм №1 - сигнал около уровня
    FAR_FROM_LEVEL = "far_from_level"  # Алгоритм №2 - цена далеко от уровня

class PatternType(Enum):
    REJECTION = "rejection"  # Паттерн на отбой (Паттерн №1)
    BREAKOUT = "breakout"    # Паттерн на пробой (Паттерн №2)
    FALSE_BREAKOUT = "false_breakout"  # Паттерн ложного пробоя (Паттерн №3)

class TradeStatus(Enum):
    PENDING = "pending"
    OPEN = "open"
    BREAKEVEN = "breakeven"
    CLOSED = "closed"
    CANCELLED = "cancelled"

class ChartStatus(Enum):
    MONITORING = "monitoring"  # Мониторинг
    PATTERN_DETECTED = "pattern_detected"
    TRADE_OPENED = "trade_opened"
    CLOSED = "closed"

class ExitReason(Enum):
    STOP_LOSS = "stop_loss"
    TAKE_PROFIT = "take_profit"
    RSI_EXIT = "rsi_exit"  # Выход по RSI
    BREAKEVEN = "breakeven"
    MANUAL = "manual"
    TIMEOUT = "timeout"
    PRICE_DISTANCE = "price_distance"

@dataclass
class Signal:
    ticker: str
    level_price: float
    signal_type: SignalType
    channel_id: str = ""
    timestamp: datetime = None
    message_id: int = 0
    additional_info: Optional[dict] = None
    timeframe: str = "H4"  # Таймфрейм из сигнала (H1, H4, D1 и т.д.)
    algorithm_type: AlgorithmType = AlgorithmType.NEAR_LEVEL  # Тип алгоритма
    
    def __post_init__(self):
        if self.timestamp is None:
            self.timestamp = datetime.now()

@dataclass
class Chart:
    signal: Signal
    status: ChartStatus
    opened_at: datetime
    timeframe: str
    level_price: float
    current_price: float
    initial_price: float  # Цена в момент получения сигнала
    rsi_values: List[float]
    volume_data: List[float]
    candlestick_data: List[dict]
    detected_patterns: List['Pattern']
    trade: Optional['Trade'] = None
    level_reached: bool = False  # Достигнут ли уровень
    impulse_detected: bool = False  # Обнаружен ли импульс
    
    def is_price_near_level(self, threshold: float = 0.02) -> bool:
        """Проверяет, находится ли цена рядом с уровнем"""
        distance = abs(self.current_price - self.level_price) / self.level_price
        return distance <= threshold
    
    def is_price_too_far(self, threshold: float = 0.05) -> bool:
        """Проверяет, не ушла ли цена слишком далеко от уровня"""
        distance = abs(self.current_price - self.level_price) / self.level_price
        return distance > threshold
    
    def is_price_reached_level(self, threshold: float = 0.01) -> bool:
        """Проверяет, достигла ли цена уровня"""
        distance = abs(self.current_price - self.level_price) / self.level_price
        return distance <= threshold
    
    def is_price_moved_opposite(self, threshold: float = 0.05) -> bool:
        """Проверяет, двинулась ли цена в противоположную сторону от уровня"""
        if self.signal.signal_type == SignalType.SUPPORT:
            # Для поддержки проверяем движение вниз
            return self.current_price < self.initial_price * (1 - threshold)
        else:
            # Для сопротивления проверяем движение вверх
            return self.current_price > self.initial_price * (1 + threshold)

@dataclass
class Trade:
    chart: Chart
    pattern_type: PatternType
    entry_price: float
    stop_loss: float
    take_profit: float
    position_size: float
    status: TradeStatus
    opened_at: datetime
    closed_at: Optional[datetime] = None
    pnl: Optional[float] = None
    exit_reason: Optional[ExitReason] = None
    breakeven_price: Optional[float] = None  # Цена безубытка
    entry_candle_index: int = 0  # Индекс свечи входа
    
    def calculate_pnl(self, current_price: float) -> float:
        """Рассчитывает текущий P&L"""
        if self.status == TradeStatus.CLOSED:
            return self.pnl or 0.0
        
        if self.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
            # Для отбоя и ложного пробоя - продажа
            return (self.entry_price - current_price) * self.position_size
        else:
            # Для пробоя - покупка
            return (current_price - self.entry_price) * self.position_size
    
    def should_move_to_breakeven(self, current_price: float) -> bool:
        """Проверяет, нужно ли перевести в безубыток"""
        # Импортируем Config локально чтобы избежать циклических импортов
        from .config import Config
        if self.status == TradeStatus.BREAKEVEN or not Config.BREAKEVEN_ENABLED:
            return False
        
        # Проверяем достижение 60% прохода к цели
        if self.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
            # Для продажи
            target_distance = self.entry_price - self.take_profit
            current_distance = self.entry_price - current_price
        else:
            # Для покупки
            target_distance = self.take_profit - self.entry_price
            current_distance = current_price - self.entry_price
        
        if target_distance > 0:
            progress_percentage = current_distance / target_distance
            return progress_percentage >= Config.BREAKEVEN_PERCENTAGE  # 60%
        
        return False

@dataclass
class Pattern:
    pattern_type: PatternType
    detected_at: datetime
    entry_price: float
    stop_loss: float
    take_profit: float
    rsi_value: float
    volume_spike: bool
    candlestick_data: dict
    signal_candle_index: int  # Индекс сигнальной свечи
    impulse_detected: bool = False  # Обнаружен ли импульс
    divergence_detected: bool = False  # Обнаружена ли дивергенция

@dataclass
class LiquidityInfo:
    """Информация о ликвидности пары"""
    ticker: str
    is_liquid: bool
    volume_24h: float
    price_change_24h: float
    spread_percentage: float
    last_updated: datetime

@dataclass
class BreakoutInfo:
    """Информация о пробое уровня"""
    breakout_candles: List[dict]  # Свечи пробоя
    breakout_confirmed: bool  # Подтвержден ли пробой
    return_candles: List[dict]  # Свечи возврата к уровню
    is_single_wave: bool  # Является ли возврат одной волной
    breakout_distance: float = 0.0  # Расстояние пробоя от уровня

@dataclass
class DivergenceInfo:
    """Информация о дивергенции"""
    price_higher_highs: List[float]  # Более высокие максимумы цены
    rsi_lower_highs: List[float]  # Более низкие максимумы RSI
    price_lower_lows: List[float]  # Более низкие минимумы цены
    rsi_higher_lows: List[float]  # Более высокие минимумы RSI
    divergence_type: str = ""  # "bullish" или "bearish" 