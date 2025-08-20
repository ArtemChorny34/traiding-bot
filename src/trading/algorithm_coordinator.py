import logging
import asyncio
from typing import Optional
from datetime import datetime
from models import Signal, AlgorithmType, Chart, ChartStatus
from data import DataProvider
from trading_view_integration import TradingViewIntegration
from pattern_detector import PatternDetector
from trade_manager import TradeManager
from config import Config

logger = logging.getLogger(__name__)

class AlgorithmCoordinator:
    """Координатор алгоритмов торговли"""
    
    def __init__(self, data_provider: DataProvider, 
                 tradingview: TradingViewIntegration,
                 pattern_detector: PatternDetector,
                 trade_manager: TradeManager):
        self.data_provider = data_provider
        self.tradingview = tradingview
        self.pattern_detector = pattern_detector
        self.trade_manager = trade_manager
        
    async def handle_signal(self, signal: Signal) -> bool:
        """Обрабатывает входящий сигнал согласно алгоритму"""
        try:
            if signal.algorithm_type == AlgorithmType.NEAR_LEVEL:
                return await self._handle_algorithm_1(signal)
            elif signal.algorithm_type == AlgorithmType.FAR_FROM_LEVEL:
                return await self._handle_algorithm_2(signal)
            else:
                logger.warning(f"Неизвестный тип алгоритма: {signal.algorithm_type}")
                return False
                
        except Exception as e:
            logger.error(f"Ошибка обработки сигнала: {e}")
            return False
    
    async def _handle_algorithm_1(self, signal: Signal) -> bool:
        """
        Алгоритм №1: Сигнал около уровня
        1. Считывает тикер, цену уровня и тип сигнала
        2. Открывает график в TradingView на нужном таймфрейме
        3. Рисует уровень на графике
        4. Ставит RSI и объёмы
        5. Ждёт реакции цены на уровень
        """
        logger.info(f"Выполняется Алгоритм №1 для {signal.ticker}")
        
        try:
            # 1. Получаем информацию о сигнале (уже есть)
            logger.info(f"Получен сигнал около уровня: {signal.ticker} - {signal.signal_type.value} на {signal.level_price}")
            
            # 2. Открываем график в TradingView с правильным таймфреймом
            chart_opened = self.tradingview.open_chart(signal)
            if not chart_opened:
                logger.error(f"Не удалось открыть график для {signal.ticker}")
                return False
            
            # 3. Создаем объект графика для мониторинга
            current_price = self.data_provider.get_current_price(signal.ticker)
            if not current_price:
                logger.error(f"Не удалось получить текущую цену для {signal.ticker}")
                return False
            
            chart = Chart(
                signal=signal,
                status=ChartStatus.MONITORING,
                opened_at=datetime.now(),
                timeframe=signal.timeframe,
                level_price=signal.level_price,
                current_price=current_price,
                initial_price=current_price,
                rsi_values=[],
                volume_data=[],
                candlestick_data=[],
                detected_patterns=[]
            )
            
            # 4. Начинаем мониторинг реакции цены на уровень
            await self._monitor_price_reaction(chart)
            
            logger.info(f"Алгоритм №1 запущен для {signal.ticker}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка в Алгоритме №1: {e}")
            return False
    
    async def _handle_algorithm_2(self, signal: Signal) -> bool:
        """
        Алгоритм №2: Цена далеко от уровня, но движется к нему
        1. Считывает сигнал
        2. Проверяет расстояние до уровня
        3. Мониторит движение к уровню
        4. При приближении переключается на Алгоритм №1
        """
        logger.info(f"Выполняется Алгоритм №2 для {signal.ticker}")
        
        try:
            # 1. Получаем текущую цену
            current_price = self.data_provider.get_current_price(signal.ticker)
            if not current_price:
                logger.error(f"Не удалось получить текущую цену для {signal.ticker}")
                return False
            
            # 2. Проверяем расстояние до уровня
            distance_percent = abs(current_price - signal.level_price) / signal.level_price * 100
            logger.info(f"Расстояние до уровня {signal.level_price}: {distance_percent:.2f}%")
            
            if distance_percent < Config.NEAR_LEVEL_THRESHOLD:
                # Цена уже близко к уровню - переключаемся на Алгоритм №1
                logger.info(f"Цена близко к уровню, переключаемся на Алгоритм №1")
                signal.algorithm_type = AlgorithmType.NEAR_LEVEL
                return await self._handle_algorithm_1(signal)
            
            # 3. Создаем объект графика для мониторинга движения к уровню
            chart = Chart(
                signal=signal,
                status=ChartStatus.MONITORING,
                opened_at=datetime.now(),
                timeframe=signal.timeframe,
                level_price=signal.level_price,
                current_price=current_price,
                initial_price=current_price,
                rsi_values=[],
                volume_data=[],
                candlestick_data=[],
                detected_patterns=[]
            )
            
            # 4. Начинаем мониторинг движения к уровню
            await self._monitor_approach_to_level(chart)
            
            logger.info(f"Алгоритм №2 запущен для {signal.ticker}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка в Алгоритме №2: {e}")
            return False
    
    async def _monitor_price_reaction(self, chart: Chart):
        """Мониторит реакцию цены на уровень (Алгоритм №1)"""
        try:
            logger.info(f"Начинаем мониторинг реакции на уровень для {chart.signal.ticker}")
            
            monitoring_duration = Config.LEVEL_MONITORING_DURATION  # например, 2 часа
            start_time = datetime.now()
            
            while (datetime.now() - start_time).seconds < monitoring_duration:
                # Получаем текущие данные
                current_price = self.data_provider.get_current_price(chart.signal.ticker)
                if not current_price:
                    await asyncio.sleep(30)
                    continue
                
                chart.current_price = current_price
                
                # Получаем данные свечей и индикаторов
                candlestick_data = self.data_provider.get_candlestick_data(
                    chart.signal.ticker, 
                    chart.timeframe, 
                    limit=50
                )
                
                if candlestick_data:
                    chart.candlestick_data = candlestick_data
                    chart.rsi_values = self.data_provider.calculate_rsi(candlestick_data)
                    chart.volume_data = [candle.get('volume', 0) for candle in candlestick_data]
                
                # Проверяем достижение уровня
                if chart.is_price_reached_level():
                    logger.info(f"Цена достигла уровня для {chart.signal.ticker}")
                    chart.level_reached = True
                    
                    # Ищем паттерны для входа
                    patterns = self.pattern_detector.detect_patterns(chart)
                    if patterns:
                        logger.info(f"Обнаружен паттерн для {chart.signal.ticker}: {patterns[0].pattern_type}")
                        chart.detected_patterns.extend(patterns)
                        chart.status = ChartStatus.PATTERN_DETECTED
                        
                        # Открываем сделку
                        trade = await self.trade_manager.open_trade(patterns[0], chart)
                        if trade:
                            chart.trade = trade
                            chart.status = ChartStatus.TRADE_OPENED
                            logger.info(f"Открыта сделка для {chart.signal.ticker}")
                            break
                
                # Проверяем, не ушла ли цена слишком далеко
                if chart.is_price_too_far(threshold=0.05):
                    logger.info(f"Цена ушла слишком далеко от уровня для {chart.signal.ticker}")
                    break
                
                # Пауза между проверками
                await asyncio.sleep(30)
            
            logger.info(f"Мониторинг завершен для {chart.signal.ticker}")
            
        except Exception as e:
            logger.error(f"Ошибка мониторинга реакции на уровень: {e}")
    
    async def _monitor_approach_to_level(self, chart: Chart):
        """Мониторит движение цены к уровню (Алгоритм №2)"""
        try:
            logger.info(f"Начинаем мониторинг движения к уровню для {chart.signal.ticker}")
            
            monitoring_duration = Config.APPROACH_MONITORING_DURATION  # например, 24 часа
            start_time = datetime.now()
            
            while (datetime.now() - start_time).seconds < monitoring_duration:
                # Получаем текущую цену
                current_price = self.data_provider.get_current_price(chart.signal.ticker)
                if not current_price:
                    await asyncio.sleep(60)
                    continue
                
                chart.current_price = current_price
                
                # Проверяем расстояние до уровня
                distance_percent = abs(current_price - chart.level_price) / chart.level_price * 100
                
                # Если цена приблизилась к уровню - переключаемся на Алгоритм №1
                if distance_percent < Config.NEAR_LEVEL_THRESHOLD:
                    logger.info(f"Цена приблизилась к уровню, переключаемся на Алгоритм №1")
                    chart.signal.algorithm_type = AlgorithmType.NEAR_LEVEL
                    await self._monitor_price_reaction(chart)
                    break
                
                # Проверяем, движется ли цена в правильном направлении
                if self._is_moving_towards_level(chart):
                    logger.info(f"Цена движется к уровню для {chart.signal.ticker}")
                else:
                    logger.info(f"Цена не движется к уровню для {chart.signal.ticker}")
                    # Можно добавить логику для закрытия мониторинга
                
                # Пауза между проверками (больше чем в Алгоритме №1)
                await asyncio.sleep(300)  # 5 минут
            
            logger.info(f"Мониторинг движения к уровню завершен для {chart.signal.ticker}")
            
        except Exception as e:
            logger.error(f"Ошибка мониторинга движения к уровню: {e}")
    
    def _is_moving_towards_level(self, chart: Chart) -> bool:
        """Проверяет, движется ли цена к уровню"""
        if len(chart.candlestick_data) < 3:
            return True  # Недостаточно данных
        
        current_price = chart.current_price
        level_price = chart.level_price
        
        # Анализируем последние несколько свечей
        recent_prices = [candle['close'] for candle in chart.candlestick_data[-3:]]
        
        if chart.signal.signal_type.value == "support":
            # Для поддержки цена должна снижаться
            return recent_prices[-1] < recent_prices[0] and current_price > level_price
        else:  # resistance
            # Для сопротивления цена должна расти
            return recent_prices[-1] > recent_prices[0] and current_price < level_price
