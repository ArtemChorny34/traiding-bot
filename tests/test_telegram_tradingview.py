#!/usr/bin/env python3
"""
Тест парсинга данных Telegram и интеграции с TradingView
Использует указанный TELEGRAM_BOT_TOKEN для тестирования
"""

import asyncio
import logging
import sys
import os
from datetime import datetime
from typing import Optional

# Добавляем путь к проекту
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.telegram_handler import TelegramHandler
from src.trading_view_integration import TradingViewIntegration
from src.models import Signal, SignalType, AlgorithmType

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

class TelegramTradingViewTest:
    """Тестовый класс для проверки парсинга и TradingView интеграции"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.telegram_handler: Optional[TelegramHandler] = None
        self.trading_view: Optional[TradingViewIntegration] = None
        self.signals_received = []
        
    async def initialize(self):
        """Инициализация компонентов"""
        try:
            # Устанавливаем токен в переменную окружения
            os.environ['TELEGRAM_BOT_TOKEN'] = self.bot_token
            
            # Инициализируем TradingView интеграцию
            self.trading_view = TradingViewIntegration()
            
            # Инициализируем Telegram обработчик
            self.telegram_handler = TelegramHandler(self.handle_test_signal)
            
            logger.info("Тестовые компоненты инициализированы")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации: {e}")
            raise
    
    async def handle_test_signal(self, signal: Signal):
        """Обработка полученного сигнала"""
        try:
            logger.info(f"Получен тестовый сигнал: {signal}")
            
            # Добавляем сигнал в список
            self.signals_received.append(signal)
            
            # Открываем график в TradingView
            success = self.trading_view.open_chart(signal)
            
            if success:
                logger.info(f"График TradingView открыт для {signal.ticker}")
                print(f"✅ График открыт: {signal.ticker} - {signal.signal_type.value} на уровне {signal.level_price}")
            else:
                logger.error(f"Не удалось открыть график для {signal.ticker}")
                print(f"❌ Ошибка открытия графика для {signal.ticker}")
                
        except Exception as e:
            logger.error(f"Ошибка обработки сигнала: {e}")
    
    def test_signal_parsing(self):
        """Тестирование парсинга различных форматов сообщений"""
        print("\n🧪 Тестирование парсинга сигналов...")
        
        # Тестовые сообщения в разных форматах
        test_messages = [
            {
                "text": """05.08.2025 по времени биржи в 19:51:49 UTC
Фьючерс: BTCUSDT
H4
📉 "Поддержка"
Цена: 42000""",
                "expected_ticker": "BTCUSDT",
                "expected_type": SignalType.SUPPORT,
                "expected_price": 42000.0
            },
            {
                "text": """06.08.2025 по времени биржи в 10:30:15 UTC
Фьючерс: ETHUSDT
H1
📈 "Сопротивление"
Цена: 2850,5""",
                "expected_ticker": "ETHUSDT",
                "expected_type": SignalType.RESISTANCE,
                "expected_price": 2850.5
            },
            {
                "text": """SOLUSDT
D1
📉 Поддержка
Цена: 185.25""",
                "expected_ticker": "SOLUSDT",
                "expected_type": SignalType.SUPPORT,
                "expected_price": 185.25
            }
        ]
        
        for i, test_case in enumerate(test_messages, 1):
            print(f"\nТест {i}: Парсинг сообщения...")
            
            # Парсим сообщение
            signal = self.telegram_handler.parse_signal_message(
                test_case["text"], 
                "test_channel", 
                i
            )
            
            if signal:
                # Проверяем результаты
                tests_passed = []
                
                # Проверка тикера
                ticker_ok = signal.ticker == test_case["expected_ticker"]
                tests_passed.append(ticker_ok)
                print(f"  Тикер: {signal.ticker} {'✅' if ticker_ok else '❌'}")
                
                # Проверка типа сигнала
                type_ok = signal.signal_type == test_case["expected_type"]
                tests_passed.append(type_ok)
                print(f"  Тип: {signal.signal_type.value} {'✅' if type_ok else '❌'}")
                
                # Проверка цены
                price_ok = abs(signal.level_price - test_case["expected_price"]) < 0.01
                tests_passed.append(price_ok)
                print(f"  Цена: {signal.level_price} {'✅' if price_ok else '❌'}")
                
                # Общий результат
                all_passed = all(tests_passed)
                print(f"  Результат: {'✅ ПРОЙДЕН' if all_passed else '❌ ПРОВАЛЕН'}")
                
                # Автоматически открываем график для успешно распарсенных сигналов
                if all_passed:
                    print(f"  Открываем график для {signal.ticker}...")
                    self.trading_view.open_chart(signal)
                    
            else:
                print(f"  ❌ Ошибка парсинга сообщения")
    
    def test_tradingview_integration(self):
        """Тестирование интеграции с TradingView"""
        print("\n📊 Тестирование интеграции с TradingView...")
        
        # Создаем тестовые сигналы
        test_signals = [
            Signal(
                ticker="BTCUSDT",
                level_price=42000.0,
                signal_type=SignalType.SUPPORT,
                timeframe="H4",
                algorithm_type=AlgorithmType.NEAR_LEVEL
            ),
            Signal(
                ticker="ETHUSDT",
                level_price=2850.0,
                signal_type=SignalType.RESISTANCE,
                timeframe="H1",
                algorithm_type=AlgorithmType.NEAR_LEVEL
            ),
            Signal(
                ticker="SOLUSDT",
                level_price=185.25,
                signal_type=SignalType.SUPPORT,
                timeframe="D1",
                algorithm_type=AlgorithmType.FAR_FROM_LEVEL
            )
        ]
        
        for i, signal in enumerate(test_signals, 1):
            print(f"\nТест {i}: Открытие графика {signal.ticker}...")
            
            # Открываем график
            success = self.trading_view.open_chart(signal)
            
            if success:
                print(f"  ✅ График {signal.ticker} открыт в TradingView")
                print(f"     Уровень: {signal.level_price}")
                print(f"     Тип: {signal.signal_type.value}")
                print(f"     Таймфрейм: {signal.timeframe}")
            else:
                print(f"  ❌ Ошибка открытия графика {signal.ticker}")
            
            # Небольшая пауза между открытиями графиков
            import time
            time.sleep(2)
    
    def run_tests(self):
        """Запуск всех тестов"""
        print("🚀 Запуск тестов Telegram + TradingView")
        print(f"📱 Используемый токен: {self.bot_token[:20]}...")
        print("=" * 60)
        
        try:
            # Тест парсинга
            self.test_signal_parsing()
            
            # Тест TradingView
            self.test_tradingview_integration()
            
            # Статистика
            print("\n📈 Статистика тестов:")
            print(f"Сигналов получено: {len(self.signals_received)}")
            
            print("\n✅ Все тесты завершены!")
            
        except Exception as e:
            logger.error(f"Ошибка выполнения тестов: {e}")
            print(f"\n❌ Ошибка тестов: {e}")

async def run_live_test(bot_token: str, duration_seconds: int = 300):
    """Запуск живого теста с реальными сообщениями"""
    print(f"\n📡 Запуск живого теста на {duration_seconds} секунд...")
    print("Ожидание реальных сообщений из Telegram каналов...")
    
    test = TelegramTradingViewTest(bot_token)
    
    try:
        await test.initialize()
        
        # Запускаем Telegram бота
        await test.telegram_handler.start()
        
        # Ждем указанное время
        await asyncio.sleep(duration_seconds)
        
        # Останавливаем бота
        await test.telegram_handler.stop()
        
        print(f"\n📊 Результаты живого теста:")
        print(f"Получено сигналов: {len(test.signals_received)}")
        
        for i, signal in enumerate(test.signals_received, 1):
            print(f"  {i}. {signal.ticker} - {signal.signal_type.value} на {signal.level_price}")
        
    except Exception as e:
        logger.error(f"Ошибка живого теста: {e}")
        print(f"❌ Ошибка живого теста: {e}")

def main():
    """Главная функция"""
    # Указанный токен
    BOT_TOKEN = "your_test_bot_token_here"  # Используйте токен из config.env
    
    print("🤖 Тест Telegram Bot + TradingView Integration")
    print("=" * 60)
    
    # Создаем тестовый объект
    test = TelegramTradingViewTest(BOT_TOKEN)
    
    # Синхронная часть тестов
    try:
        asyncio.run(test.initialize())
        test.run_tests()
    except Exception as e:
        logger.error(f"Ошибка синхронных тестов: {e}")
        print(f"❌ Ошибка: {e}")
        return
    
    # Спрашиваем пользователя о живом тесте
    print("\n🔴 Дополнительные опции:")
    print("1. Запустить живой тест (ожидание реальных сообщений)")
    print("2. Завершить")
    
    try:
        choice = input("\nВыберите опцию (1-2): ").strip()
        
        if choice == "1":
            duration = input("Длительность теста в секундах (по умолчанию 300): ").strip()
            duration = int(duration) if duration.isdigit() else 300
            
            # Запускаем живой тест
            asyncio.run(run_live_test(BOT_TOKEN, duration))
        
        print("\n👋 Тестирование завершено!")
        
    except KeyboardInterrupt:
        print("\n👋 Тест прерван пользователем")
    except Exception as e:
        logger.error(f"Ошибка: {e}")
        print(f"❌ Ошибка: {e}")

if __name__ == "__main__":
    main()
