import re
import logging
import asyncio
from datetime import datetime
from typing import Optional, Tuple, Callable, Any
from telegram import Update
from telegram.ext import Application, MessageHandler, filters, ContextTypes
from models import Signal, SignalType, AlgorithmType
from config import Config

logger = logging.getLogger(__name__)

class TelegramHandler:
    def __init__(self, signal_callback: Callable[[Signal], Any]):
        self.signal_callback = signal_callback
        self.application: Optional[Application] = None
        
    async def start(self):
        """Запускает Telegram бота"""
        if not Config.TELEGRAM_BOT_TOKEN or Config.TELEGRAM_BOT_TOKEN == 'your_telegram_bot_token_here':
            raise ValueError("TELEGRAM_BOT_TOKEN не установлен или установлен неправильно")
            
        self.application = Application.builder().token(Config.TELEGRAM_BOT_TOKEN).build()
        
        # Инициализируем application и удаляем webhook
        await self.application.initialize()
        
        # Удаляем webhook если он установлен (должно быть до start_polling)
        try:
            await self.application.bot.delete_webhook(drop_pending_updates=True)
            logger.info("Webhook удален")
            
            # Дополнительная очистка pending updates
            await asyncio.sleep(2)
            await self.application.bot.get_updates(offset=-1, limit=1)
            logger.info("Pending updates очищены")
        except Exception as e:
            logger.warning(f"Ошибка очистки webhook/updates: {e}")
        
        # Обработчики каналов убраны - каналы больше не используются
        
        # Добавляем обработчик для админа
        if Config.ADMIN_CHAT_ID and Config.ADMIN_CHAT_ID != 'your_admin_chat_id_here':
            try:
                admin_id = int(Config.ADMIN_CHAT_ID)
                self.application.add_handler(
                    MessageHandler(
                        filters.Chat(chat_id=admin_id),
                        self.handle_admin_message
                    )
                )
                logger.info(f"Добавлен обработчик для админа: {admin_id}")
            except ValueError:
                logger.warning(f"Неверный формат ADMIN_CHAT_ID: {Config.ADMIN_CHAT_ID}")
        else:
            logger.warning("ADMIN_CHAT_ID не установлен или установлен неправильно")
        
        await self.application.start()
        
        if self.application.updater:
            # Настраиваем polling с улучшенной обработкой ошибок
            await self.application.updater.start_polling(
                drop_pending_updates=True,
                allowed_updates=["message"],
                timeout=30,
                read_timeout=30,
                write_timeout=30,
                connect_timeout=30,
                pool_timeout=30
            )
        
        logger.info("Telegram бот запущен")
        
    def add_debug_handler(self, debug_handler: Callable[[Update, ContextTypes.DEFAULT_TYPE], Any]) -> None:
        """Добавляет debug обработчик для всех сообщений"""
        if self.application:
            from telegram.ext import MessageHandler, filters
            self.application.add_handler(MessageHandler(filters.ALL, debug_handler))
            logger.info("Добавлен debug обработчик для всех сообщений")
        
    async def stop(self):
        """Останавливает Telegram бота"""
        if self.application:
            if self.application.updater:
                await self.application.updater.stop()
            await self.application.stop()
            await self.application.shutdown()
            

    async def handle_admin_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обрабатывает сообщения от администратора"""
        try:
            # Проверяем, что сообщение содержит текст
            if not update.message or not update.message.text:
                logger.debug("Пропущено сообщение без текста от админа")
                return
                
            logger.info(f"Получено сообщение от админа: {update.message.text}")
            
            signal = self.parse_signal_message(update.message.text, update.message.message_id)
            if signal:
                logger.info(f"Сигнал от админа обработан: {signal.ticker} - {signal.signal_type.value}")
                await self.signal_callback(signal)
            else:
                logger.debug("Сообщение от админа не является торговым сигналом")
        except Exception as e:
            logger.error(f"Ошибка обработки сообщения от админа: {e}")
    
    def parse_signal_message(self, message_text: str, message_id: int) -> Optional[Signal]:
        """Парсит сообщение и извлекает сигнал"""
        try:
            # Используем алгоритм NEAR_LEVEL по умолчанию (можно настроить через конфиг)
            algorithm_type = AlgorithmType.NEAR_LEVEL
            
            # Новый формат сообщений:
            # "05.08.2025 по времени биржи в 19:51:49 UTC
            # Фьючерс: MEMEUSDT
            # H4
            # 📉 "Поддержка"
            # Цена: 0,001635"
            
            text = message_text.strip()
            
            # Извлекаем дату и время
            date_match = re.search(r'(\d{2}\.\d{2}\.\d{4})', text)
            time_match = re.search(r'(\d{2}:\d{2}:\d{2})', text)
            
            # Извлекаем тикер (после "Фьючерс:")
            ticker_match = re.search(r'[Фф]ьючерс:\s*([A-Z0-9]+)', text)
            if not ticker_match:
                # Пробуем найти просто тикер в тексте
                ticker_match = re.search(r'([A-Z0-9]{6,12})', text)
            
            if not ticker_match:
                logger.warning(f"Не удалось найти тикер в сообщении: {text}")
                return None
                
            ticker = ticker_match.group(1).upper()
            
            # Извлекаем таймфрейм
            timeframe_match = re.search(r'\b(H1|H4|D1|M15|M30|W1|MN1|1H|4H|1D)\b', text)
            timeframe = timeframe_match.group(1) if timeframe_match else "H4"
            
            # Стандартизируем таймфрейм
            if timeframe in ["1H"]:
                timeframe = "H1"
            elif timeframe in ["4H"]:
                timeframe = "H4"
            elif timeframe in ["1D"]:
                timeframe = "D1"
            
            # Определяем тип сигнала по эмодзи и тексту
            signal_type = None
            text_lower = text.lower()
            
            if '📉' in text or 'поддержка' in text_lower or 'support' in text_lower:
                signal_type = SignalType.SUPPORT
            elif '📈' in text or 'сопротивление' in text_lower or 'resistance' in text_lower:
                signal_type = SignalType.RESISTANCE
            else:
                logger.warning(f"Не удалось определить тип сигнала в сообщении: {text}")
                return None
            
            # Извлекаем цену (после "Цена:")
            price_match = re.search(r'[Цц]ена:\s*([0-9]+[,.]?[0-9]*)', text)
            if not price_match:
                # Пробуем найти просто число
                price_match = re.search(r'([0-9]+[,.]?[0-9]*)', text)
            
            if not price_match:
                logger.warning(f"Не удалось найти цену в сообщении: {text}")
                return None
                
            price_str = price_match.group(1).replace(',', '.')
            level_price = float(price_str)
            
            # Создаем timestamp из сообщения или используем текущее время
            signal_timestamp = datetime.now()
            if date_match and time_match:
                try:
                    date_str = date_match.group(1)
                    time_str = time_match.group(1)
                    signal_timestamp = datetime.strptime(f"{date_str} {time_str}", "%d.%m.%Y %H:%M:%S")
                except ValueError:
                    pass  # Используем текущее время
            
            # Создаем объект сигнала
            signal = Signal(
                ticker=ticker,
                level_price=level_price,
                signal_type=signal_type,
                channel_id=channel_id,
                timestamp=signal_timestamp,
                message_id=message_id,
                timeframe=timeframe,
                algorithm_type=algorithm_type,
                additional_info={
                    'raw_message': message_text,
                    'date_extracted': date_match.group(1) if date_match else None,
                    'time_extracted': time_match.group(1) if time_match else None
                }
            )
            
            logger.info(f"Парсинг сигнала: {signal}")
            return signal
            
        except Exception as e:
            logger.error(f"Ошибка парсинга сообщения: {e}")
            logger.error(f"Текст сообщения: {message_text}")
            return None
    
    async def send_notification(self, chat_id: str, message: str) -> None:
        """Отправляет уведомление в Telegram"""
        try:
            if self.application and self.application.bot:
                await self.application.bot.send_message(
                    chat_id=chat_id,
                    text=message,
                    parse_mode='HTML'
                )
        except Exception as e:
            logger.error(f"Ошибка отправки уведомления: {e}")
    
    async def send_chart_opened_notification(self, signal: Signal):
        """Уведомление об открытии графика"""
        message = f"📊 <b>Открыт график</b>\n" \
                  f"Тикер: <code>{signal.ticker}</code>\n" \
                  f"Уровень: <code>{signal.level_price}</code>\n" \
                  f"Тип: {signal.signal_type.value}\n" \
                  f"Канал: {signal.channel_id}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message)
    
    async def send_level_reached_notification(self, chart):
        """Уведомление о достижении уровня"""
        message = f"🎯 <b>Достигнут уровень</b>\n" \
                  f"Тикер: <code>{chart.signal.ticker}</code>\n" \
                  f"Уровень: <code>{chart.level_price}</code>\n" \
                  f"Текущая цена: <code>{chart.current_price}</code>\n" \
                  f"Время: {datetime.now().strftime('%H:%M:%S')}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message)
    
    async def send_pattern_detected_notification(self, chart, pattern_type: str):
        """Уведомление об обнаружении паттерна"""
        message = f"🎯 <b>Обнаружен паттерн</b>\n" \
                  f"Тикер: <code>{chart.signal.ticker}</code>\n" \
                  f"Паттерн: {pattern_type}\n" \
                  f"Цена: <code>{chart.current_price}</code>\n" \
                  f"Время: {datetime.now().strftime('%H:%M:%S')}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message)
    
    async def send_trade_opened_notification(self, trade):
        """Уведомление об открытии сделки"""
        message = f"💰 <b>Открыта сделка</b>\n" \
                  f"Тикер: <code>{trade.chart.signal.ticker}</code>\n" \
                  f"Тип: {trade.pattern_type.value}\n" \
                  f"Вход: <code>{trade.entry_price}</code>\n" \
                  f"Стоп: <code>{trade.stop_loss}</code>\n" \
                  f"Тейк: <code>{trade.take_profit}</code>\n" \
                  f"Размер: <code>{trade.position_size:.4f}</code>\n" \
                  f"Время: {trade.opened_at.strftime('%H:%M:%S')}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message)
    
    async def send_breakeven_notification(self, trade):
        """Уведомление о переводе в безубыток"""
        message = f"⚖️ <b>Перевод в безубыток</b>\n" \
                  f"Тикер: <code>{trade.chart.signal.ticker}</code>\n" \
                  f"Новый стоп: <code>{trade.breakeven_price}</code>\n" \
                  f"Время: {datetime.now().strftime('%H:%M:%S')}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message)
    
    async def send_trade_closed_notification(self, trade, pnl: float):
        """Уведомление о закрытии сделки"""
        emoji = "✅" if pnl > 0 else "❌"
        message = f"{emoji} <b>Сделка закрыта</b>\n" \
                  f"Тикер: <code>{trade.chart.signal.ticker}</code>\n" \
                  f"Тип: {trade.pattern_type.value}\n" \
                  f"P&L: <code>{pnl:.2f}</code>\n" \
                  f"Причина: {trade.exit_reason.value}\n" \
                  f"Время: {trade.closed_at.strftime('%H:%M:%S')}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message)
    
    async def send_chart_closed_notification(self, chart, reason: str):
        """Уведомление о закрытии графика"""
        message = f"📊 <b>График закрыт</b>\n" \
                  f"Тикер: <code>{chart.signal.ticker}</code>\n" \
                  f"Причина: {reason}\n" \
                  f"Время: {datetime.now().strftime('%H:%M:%S')}"
        
        if Config.ADMIN_CHAT_ID:
            await self.send_notification(Config.ADMIN_CHAT_ID, message) 