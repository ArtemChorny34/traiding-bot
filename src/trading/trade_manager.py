import logging
import asyncio
from typing import Optional, List
from datetime import datetime
from models import Trade, TradeStatus, PatternType, ExitReason
from data import DataProvider
from config import Config

logger = logging.getLogger(__name__)

class TradeManager:
    def __init__(self, data_provider: DataProvider):
        self.data_provider = data_provider
        self.open_trades: List[Trade] = []
        self.closed_trades: List[Trade] = []
        
    async def open_trade(self, pattern, chart) -> Optional[Trade]:
        """Открывает новую сделку"""
        try:
            # Проверяем лимиты
            if len(self.open_trades) >= Config.MAX_OPEN_TRADES:
                logger.warning(f"Достигнут лимит открытых сделок: {Config.MAX_OPEN_TRADES}")
                return None
                
            # Получаем текущую цену
            current_price = self.data_provider.get_current_price(chart.signal.ticker)
            if not current_price:
                logger.error(f"Не удалось получить текущую цену для {chart.signal.ticker}")
                return None
                
            # Рассчитываем размер позиции
            position_size = self._calculate_position_size(pattern.entry_price, pattern.stop_loss)
            if not position_size:
                logger.error("Не удалось рассчитать размер позиции")
                return None
                
            # Создаем сделку
            trade = Trade(
                chart=chart,
                pattern_type=pattern.pattern_type,
                entry_price=pattern.entry_price,
                stop_loss=pattern.stop_loss,
                take_profit=pattern.take_profit,
                position_size=position_size,
                status=TradeStatus.PENDING,
                opened_at=datetime.now(),
                entry_candle_index=pattern.signal_candle_index
            )
            
            # Выполняем вход в позицию
            success = await self._execute_entry_order(trade)
            if success:
                trade.status = TradeStatus.OPEN
                self.open_trades.append(trade)
                logger.info(f"Открыта сделка: {trade}")
                return trade
            else:
                logger.error("Не удалось выполнить вход в позицию")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка открытия сделки: {e}")
            return None
    
    async def close_trade(self, trade: Trade, reason: ExitReason) -> bool:
        """Закрывает сделку"""
        try:
            if trade.status == TradeStatus.CLOSED:
                return True
                
            # Получаем текущую цену для расчета P&L
            current_price = self.data_provider.get_current_price(trade.chart.signal.ticker)
            if current_price:
                trade.pnl = trade.calculate_pnl(current_price)
                
            # Выполняем выход из позиции
            success = await self._execute_exit_order(trade)
            if success:
                trade.status = TradeStatus.CLOSED
                trade.closed_at = datetime.now()
                trade.exit_reason = reason
                
                # Перемещаем в закрытые сделки
                if trade in self.open_trades:
                    self.open_trades.remove(trade)
                self.closed_trades.append(trade)
                
                logger.info(f"Закрыта сделка: {trade}, P&L: {trade.pnl}")
                return True
            else:
                logger.error("Не удалось выполнить выход из позиции")
                return False
                
        except Exception as e:
            logger.error(f"Ошибка закрытия сделки: {e}")
            return False
    
    async def update_trades(self):
        """Обновляет статус открытых сделок"""
        for trade in self.open_trades[:]:  # Копируем список для безопасного удаления
            try:
                current_price = self.data_provider.get_current_price(trade.chart.signal.ticker)
                if not current_price:
                    continue
                    
                # Проверяем стоп-лосс
                if self._should_stop_loss(trade, current_price):
                    await self.close_trade(trade, ExitReason.STOP_LOSS)
                    continue
                    
                # Проверяем тейк-профит
                if self._should_take_profit(trade, current_price):
                    await self.close_trade(trade, ExitReason.TAKE_PROFIT)
                    continue
                    
                # Проверяем перевод в безубыток
                if self._should_move_to_breakeven(trade, current_price):
                    await self._move_to_breakeven(trade)
                    
                # Проверяем выход по RSI
                if self._should_exit_by_rsi(trade):
                    await self.close_trade(trade, ExitReason.RSI_EXIT)
                    continue
                    
            except Exception as e:
                logger.error(f"Ошибка обновления сделки {trade}: {e}")
    
    def _calculate_position_size(self, entry_price: float, stop_loss: float) -> Optional[float]:
        """Рассчитывает размер позиции на основе риска"""
        try:
            # Получаем баланс
            balance = self.data_provider.get_balance()
            if not balance:
                return None
                
            # Рассчитываем риск в деньгах
            risk_amount = balance * Config.RISK_PER_TRADE
            
            # Рассчитываем размер позиции
            price_difference = abs(entry_price - stop_loss)
            if price_difference == 0:
                return None
                
            position_size = risk_amount / price_difference
            
            # Проверяем минимальный размер
            min_size = self.data_provider.get_min_order_size("BTCUSDT")  # Пример
            if min_size and position_size < min_size:
                position_size = min_size
                
            return position_size
            
        except Exception as e:
            logger.error(f"Ошибка расчета размера позиции: {e}")
            return None
    
    async def _execute_entry_order(self, trade: Trade) -> bool:
        """Выполняет вход в позицию"""
        try:
            # Определяем тип ордера
            if trade.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
                # Продажа
                order_type = 'sell'
            else:
                # Покупка
                order_type = 'buy'
                
            # Создаем ордер
            order = await self._create_order(
                symbol=trade.chart.signal.ticker,
                order_type=order_type,
                amount=trade.position_size,
                price=trade.entry_price
            )
            
            return order is not None
            
        except Exception as e:
            logger.error(f"Ошибка выполнения входа в позицию: {e}")
            return False
    
    async def _execute_exit_order(self, trade: Trade) -> bool:
        """Выполняет выход из позиции"""
        try:
            # Определяем тип ордера для выхода
            if trade.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
                # Покупка для закрытия продажи
                order_type = 'buy'
            else:
                # Продажа для закрытия покупки
                order_type = 'sell'
                
            # Создаем ордер
            order = await self._create_order(
                symbol=trade.chart.signal.ticker,
                order_type=order_type,
                amount=trade.position_size,
                price=None  # Рыночный ордер
            )
            
            return order is not None
            
        except Exception as e:
            logger.error(f"Ошибка выполнения выхода из позиции: {e}")
            return False
    
    async def _create_order(self, symbol: str, order_type: str, amount: float, price: Optional[float] = None):
        """Создает ордер на бирже"""
        try:
            if price:
                # Лимитный ордер
                order = self.data_provider.exchange.create_limit_order(
                    symbol=symbol,
                    side=order_type,
                    amount=amount,
                    price=price
                )
            else:
                # Рыночный ордер
                order = self.data_provider.exchange.create_market_order(
                    symbol=symbol,
                    side=order_type,
                    amount=amount
                )
                
            logger.info(f"Создан ордер: {order}")
            return order
            
        except Exception as e:
            logger.error(f"Ошибка создания ордера: {e}")
            return None
    
    def _should_stop_loss(self, trade: Trade, current_price: float) -> bool:
        """Проверяет, нужно ли сработать стоп-лосс"""
        if trade.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
            # Для продажи стоп-лосс выше цены входа
            return current_price >= trade.stop_loss
        else:
            # Для покупки стоп-лосс ниже цены входа
            return current_price <= trade.stop_loss
    
    def _should_take_profit(self, trade: Trade, current_price: float) -> bool:
        """Проверяет, нужно ли сработать тейк-профит"""
        if trade.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
            # Для продажи тейк-профит ниже цены входа
            return current_price <= trade.take_profit
        else:
            # Для покупки тейк-профит выше цены входа
            return current_price >= trade.take_profit
    
    def _should_move_to_breakeven(self, trade: Trade, current_price: float) -> bool:
        """Проверяет, нужно ли перевести в безубыток"""
        if trade.status == TradeStatus.BREAKEVEN or not Config.BREAKEVEN_ENABLED:
            return False
            
        # Проверяем достижение 60% прохода к цели
        if trade.pattern_type in [PatternType.REJECTION, PatternType.FALSE_BREAKOUT]:
            # Для продажи
            target_distance = trade.entry_price - trade.take_profit
            current_distance = trade.entry_price - current_price
        else:
            # Для покупки
            target_distance = trade.take_profit - trade.entry_price
            current_distance = current_price - trade.entry_price
        
        if target_distance > 0:
            progress_percentage = current_distance / target_distance
            return progress_percentage >= Config.BREAKEVEN_PERCENTAGE  # 60%
        
        return False
    
    def _should_exit_by_rsi(self, trade: Trade) -> bool:
        """Проверяет, нужно ли выйти по RSI"""
        rsi_values = trade.chart.rsi_values
        if not rsi_values:
            return False
            
        current_rsi = rsi_values[-1]
        
        # Проверяем закрепление RSI в противоположных зонах
        if trade.chart.signal.signal_type.value == "support":
            # Для поддержки - выход при закреплении ниже 30
            return current_rsi < Config.RSI_OVERSOLD
        else:  # resistance
            # Для сопротивления - выход при закреплении выше 70
            return current_rsi > Config.RSI_OVERBOUGHT
    
    async def _move_to_breakeven(self, trade: Trade):
        """Переводит сделку в безубыток"""
        try:
            # Обновляем стоп-лосс на цену входа
            trade.stop_loss = trade.entry_price
            trade.breakeven_price = trade.entry_price
            trade.status = TradeStatus.BREAKEVEN
            
            logger.info(f"Сделка переведена в безубыток: {trade}")
            
        except Exception as e:
            logger.error(f"Ошибка перевода в безубыток: {e}")
    
    def get_total_pnl(self) -> float:
        """Получает общий P&L"""
        total_pnl = 0.0
        
        # P&L открытых сделок
        for trade in self.open_trades:
            current_price = self.data_provider.get_current_price(trade.chart.signal.ticker)
            if current_price:
                total_pnl += trade.calculate_pnl(current_price)
                
        # P&L закрытых сделок
        for trade in self.closed_trades:
            total_pnl += trade.pnl or 0.0
            
        return total_pnl
    
    def get_trade_statistics(self) -> dict:
        """Получает статистику сделок"""
        total_trades = len(self.closed_trades)
        winning_trades = len([t for t in self.closed_trades if (t.pnl or 0) > 0])
        losing_trades = len([t for t in self.closed_trades if (t.pnl or 0) < 0])
        
        win_rate = (winning_trades / total_trades * 100) if total_trades > 0 else 0
        
        return {
            'total_trades': total_trades,
            'winning_trades': winning_trades,
            'losing_trades': losing_trades,
            'win_rate': win_rate,
            'total_pnl': self.get_total_pnl(),
            'open_trades': len(self.open_trades)
        } 