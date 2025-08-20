import logging
import asyncio
from typing import List, Optional
from datetime import datetime, timedelta
from models import Chart, ChartStatus, Signal, Pattern
from data import DataProvider
from pattern_detector import PatternDetector
from trading_view_integration import TradingViewIntegration
from config import Config

logger = logging.getLogger(__name__)

class ChartMonitor:
    def __init__(self, data_provider: DataProvider, pattern_detector: PatternDetector, 
                 trading_view: TradingViewIntegration):
        self.data_provider = data_provider
        self.pattern_detector = pattern_detector
        self.trading_view = trading_view
        self.active_charts: List[Chart] = []
        self.telegram_handler = None  # Будет установлен из main.py
        
    def set_telegram_handler(self, telegram_handler):
        """Устанавливает обработчик Telegram для уведомлений"""
        self.telegram_handler = telegram_handler
        
    async def open_chart(self, signal: Signal) -> Optional[Chart]:
        """Открывает новый график для мониторинга"""
        try:
            # Проверяем лимиты
            if len(self.active_charts) >= Config.MAX_OPEN_CHARTS:
                logger.warning(f"Достигнут лимит открытых графиков: {Config.MAX_OPEN_CHARTS}")
                return None
                
            # Получаем рыночные данные
            candlestick_data = self.data_provider.get_ohlcv(
                signal.ticker, 
                Config.DEFAULT_TIMEFRAME, 
                limit=100
            )
            
            if not candlestick_data:
                logger.error(f"Не удалось получить данные для {signal.ticker}")
                return None
                
            # Рассчитываем RSI
            rsi_values = self.data_provider.calculate_rsi(candlestick_data, Config.RSI_PERIOD)
            
            # Получаем данные объема
            volume_data = self.data_provider.get_volume_data(candlestick_data)
            
            # Получаем текущую цену
            current_price = self.data_provider.get_current_price(signal.ticker)
            if not current_price:
                logger.error(f"Не удалось получить текущую цену для {signal.ticker}")
                return None
                
            # Создаем объект графика
            chart = Chart(
                signal=signal,
                status=ChartStatus.MONITORING,
                opened_at=datetime.now(),
                timeframe=Config.DEFAULT_TIMEFRAME,
                level_price=signal.level_price,
                current_price=current_price,
                initial_price=current_price,
                rsi_values=rsi_values,
                volume_data=volume_data,
                candlestick_data=candlestick_data,
                detected_patterns=[]
            )
            
            # Открываем график в TradingView
            self.trading_view.open_chart(signal, Config.DEFAULT_TIMEFRAME)
            
            # Добавляем в активные графики
            self.active_charts.append(chart)
            
            logger.info(f"Открыт график для {signal.ticker} на уровне {signal.level_price}")
            return chart
            
        except Exception as e:
            logger.error(f"Ошибка открытия графика: {e}")
            return None
    
    async def update_charts(self):
        """Обновляет все активные графики"""
        for chart in self.active_charts[:]:  # Копируем список для безопасного удаления
            try:
                await self._update_chart(chart)
            except Exception as e:
                logger.error(f"Ошибка обновления графика {chart.signal.ticker}: {e}")
    
    async def _update_chart(self, chart: Chart):
        """Обновляет конкретный график"""
        try:
            # Получаем новые данные
            new_candlestick_data = self.data_provider.get_ohlcv(
                chart.signal.ticker,
                chart.timeframe,
                limit=100
            )
            
            if not new_candlestick_data:
                return
                
            # Обновляем данные графика
            chart.candlestick_data = new_candlestick_data
            chart.rsi_values = self.data_provider.calculate_rsi(new_candlestick_data, Config.RSI_PERIOD)
            chart.volume_data = self.data_provider.get_volume_data(new_candlestick_data)
            
            # Получаем текущую цену
            current_price = self.data_provider.get_current_price(chart.signal.ticker)
            if current_price:
                chart.current_price = current_price
                
            # Проверяем достижение уровня
            if not chart.level_reached and chart.is_price_reached_level():
                chart.level_reached = True
                logger.info(f"Достигнут уровень для {chart.signal.ticker}")
                
                # Отправляем уведомление о достижении уровня
                if self.telegram_handler:
                    await self.telegram_handler.send_level_reached_notification(chart)
                
            # Проверяем условия закрытия графика
            if self._should_close_chart(chart):
                reason = self._get_close_reason(chart)
                await self.close_chart(chart, reason)
                return
                
            # Ищем паттерны только если уровень достигнут
            if chart.level_reached:
                patterns = self.pattern_detector.detect_patterns(chart)
                
                # Обновляем обнаруженные паттерны
                if patterns:
                    chart.detected_patterns.extend(patterns)
                    chart.status = ChartStatus.PATTERN_DETECTED
                    logger.info(f"Обнаружены паттерны для {chart.signal.ticker}: {[p.pattern_type.value for p in patterns]}")
                
        except Exception as e:
            logger.error(f"Ошибка обновления графика {chart.signal.ticker}: {e}")
    
    def _should_close_chart(self, chart: Chart) -> bool:
        """Проверяет, нужно ли закрыть график"""
        try:
            # Проверяем время ожидания
            time_since_open = datetime.now() - chart.opened_at
            if time_since_open > timedelta(hours=Config.MAX_WAIT_TIME):
                logger.info(f"График {chart.signal.ticker} закрыт по времени ожидания")
                return True
                
            # Проверяем расстояние от уровня
            if chart.is_price_too_far(Config.PRICE_DISTANCE_THRESHOLD):
                logger.info(f"График {chart.signal.ticker} закрыт - цена ушла далеко от уровня")
                return True
                
            # Проверяем, есть ли уже открытая сделка
            if chart.trade and chart.trade.status.value in ['open', 'breakeven']:
                return False
                
            return False
            
        except Exception as e:
            logger.error(f"Ошибка проверки условий закрытия графика: {e}")
            return False
    
    def _get_close_reason(self, chart: Chart) -> str:
        """Определяет причину закрытия графика"""
        time_since_open = datetime.now() - chart.opened_at
        if time_since_open > timedelta(hours=Config.MAX_WAIT_TIME):
            return "timeout"
        elif chart.is_price_too_far(Config.PRICE_DISTANCE_THRESHOLD):
            return "price_distance"
        else:
            return "manual"
    
    async def close_chart(self, chart: Chart, reason: str = "manual"):
        """Закрывает график"""
        try:
            chart.status = ChartStatus.CLOSED
            
            if chart in self.active_charts:
                self.active_charts.remove(chart)
                
            # Отправляем уведомление о закрытии графика
            if self.telegram_handler:
                await self.telegram_handler.send_chart_closed_notification(chart, reason)
                
            logger.info(f"График {chart.signal.ticker} закрыт. Причина: {reason}")
            
        except Exception as e:
            logger.error(f"Ошибка закрытия графика {chart.signal.ticker}: {e}")
    
    def get_chart_by_signal(self, signal: Signal) -> Optional[Chart]:
        """Получает график по сигналу"""
        for chart in self.active_charts:
            if (chart.signal.ticker == signal.ticker and 
                chart.signal.level_price == signal.level_price and
                chart.signal.signal_type == signal.signal_type):
                return chart
        return None
    
    def get_chart_by_ticker(self, ticker: str) -> Optional[Chart]:
        """Получает график по тикеру"""
        for chart in self.active_charts:
            if chart.signal.ticker == ticker:
                return chart
        return None
    
    def get_active_charts_count(self) -> int:
        """Получает количество активных графиков"""
        return len(self.active_charts)
    
    def get_charts_with_patterns(self) -> List[Chart]:
        """Получает графики с обнаруженными паттернами"""
        return [chart for chart in self.active_charts if chart.detected_patterns]
    
    def get_chart_statistics(self) -> dict:
        """Получает статистику графиков"""
        total_charts = len(self.active_charts)
        monitoring_charts = len([c for c in self.active_charts if c.status == ChartStatus.MONITORING])
        pattern_charts = len([c for c in self.active_charts if c.status == ChartStatus.PATTERN_DETECTED])
        trade_charts = len([c for c in self.active_charts if c.status == ChartStatus.TRADE_OPENED])
        
        return {
            'total_active': total_charts,
            'monitoring': monitoring_charts,
            'pattern_detected': pattern_charts,
            'trade_opened': trade_charts,
            'max_allowed': Config.MAX_OPEN_CHARTS
        }
    
    async def cleanup_old_charts(self):
        """Очищает старые графики"""
        current_time = datetime.now()
        
        for chart in self.active_charts[:]:
            try:
                # Проверяем время жизни графика
                age = current_time - chart.opened_at
                if age > timedelta(hours=Config.MAX_WAIT_TIME):
                    await self.close_chart(chart, "timeout")
                    
            except Exception as e:
                logger.error(f"Ошибка очистки старого графика {chart.signal.ticker}: {e}")
    
    def get_chart_info(self, chart: Chart) -> dict:
        """Получает информацию о графике"""
        return {
            'ticker': chart.signal.ticker,
            'level_price': chart.level_price,
            'signal_type': chart.signal.signal_type.value,
            'current_price': chart.current_price,
            'status': chart.status.value,
            'opened_at': chart.opened_at.isoformat(),
            'timeframe': chart.timeframe,
            'detected_patterns': [p.pattern_type.value for p in chart.detected_patterns],
            'has_trade': chart.trade is not None,
            'price_distance': abs(chart.current_price - chart.level_price) / chart.level_price,
            'level_reached': chart.level_reached
        } 