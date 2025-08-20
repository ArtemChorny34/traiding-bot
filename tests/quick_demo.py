#!/usr/bin/env python3
"""
Быстрая демонстрация парсинга Telegram сообщений и открытия TradingView
"""

import webbrowser
import re
from datetime import datetime
from enum import Enum

# Простые модели для демо
class SignalType(Enum):
    SUPPORT = "поддержка"
    RESISTANCE = "сопротивление"

class SimpleTradingViewDemo:
    """Упрощенная демонстрация"""
    
    def __init__(self):
        self.base_url = "https://www.tradingview.com/chart/"
    
    def parse_telegram_message(self, message_text: str):
        """Простой парсер сообщений Telegram"""
        print(f"\n📱 Парсинг сообщения:")
        print(f"   {message_text[:100]}...")
        
        # Извлекаем тикер
        ticker_match = re.search(r'[Фф]ьючерс:\s*([A-Z0-9]+)', message_text)
        if not ticker_match:
            ticker_match = re.search(r'([A-Z0-9]{6,12})', message_text)
        
        if not ticker_match:
            print("❌ Тикер не найден")
            return None
        
        ticker = ticker_match.group(1).upper()
        print(f"✅ Тикер: {ticker}")
        
        # Определяем тип сигнала
        text_lower = message_text.lower()
        if '📉' in message_text or 'поддержка' in text_lower:
            signal_type = SignalType.SUPPORT
        elif '📈' in message_text or 'сопротивление' in text_lower:
            signal_type = SignalType.RESISTANCE
        else:
            print("❌ Тип сигнала не определен")
            return None
        
        print(f"✅ Тип: {signal_type.value}")
        
        # Извлекаем цену
        price_match = re.search(r'[Цц]ена:\s*([0-9]+[,.]?[0-9]*)', message_text)
        if not price_match:
            price_match = re.search(r'([0-9]+[,.]?[0-9]*)', message_text)
        
        if not price_match:
            print("❌ Цена не найдена")
            return None
        
        price_str = price_match.group(1).replace(',', '.')
        price = float(price_str)
        print(f"✅ Цена: {price}")
        
        # Извлекаем таймфрейм
        timeframe_match = re.search(r'\b(H1|H4|D1|M15|M30|1H|4H|1D)\b', message_text)
        timeframe = timeframe_match.group(1) if timeframe_match else "H4"
        print(f"✅ Таймфрейм: {timeframe}")
        
        return {
            'ticker': ticker,
            'signal_type': signal_type,
            'price': price,
            'timeframe': timeframe
        }
    
    def open_tradingview_chart(self, signal_data):
        """Открывает график в TradingView"""
        if not signal_data:
            return False
        
        print(f"\n📊 Открытие графика TradingView...")
        
        # Формируем URL
        symbol = signal_data['ticker']
        timeframe = "240" if signal_data['timeframe'] == "H4" else "60"  # Конвертация
        price = signal_data['price']
        level_type = signal_data['signal_type'].value
        
        url = f"{self.base_url}?symbol={symbol}&interval={timeframe}"
        url += f"&shape=horizontal_line&price={price}&text={level_type}"
        url += "&studies=RSI@tv-basicstudies-26"  # RSI
        url += "&studies=Volume@tv-basicstudies-9"  # Volume
        
        print(f"   URL: {url}")
        
        # Открываем браузер
        try:
            webbrowser.open(url)
            print(f"✅ График открыт для {symbol}")
            return True
        except Exception as e:
            print(f"❌ Ошибка открытия: {e}")
            return False

def demo_with_test_token():
    """Демонстрация с тестовым токеном"""
    TOKEN = "your_test_bot_token_here"  # Используйте токен из config.env
    
    print("🤖 Демонстрация с Telegram Bot Token")
    print("=" * 50)
    print(f"📱 Token: {TOKEN[:20]}...")
    print("\n⚠️  Примечание: Для полноценной работы с Telegram нужны настроенные каналы")
    print("    Данная демонстрация показывает только парсинг и TradingView интеграцию")

def main():
    """Главная функция демонстрации"""
    print("🚀 Быстрая демонстрация Telegram + TradingView")
    print("=" * 60)
    
    demo_with_test_token()
    
    # Создаем демо объект
    demo = SimpleTradingViewDemo()
    
    # Тестовые сообщения
    test_messages = [
        """05.08.2025 по времени биржи в 19:51:49 UTC
Фьючерс: BTCUSDT
H4
📉 "Поддержка"
Цена: 42000""",
        
        """06.08.2025 по времени биржи в 10:30:15 UTC
Фьючерс: ETHUSDT
H1
📈 "Сопротивление"
Цена: 2850,5""",
        
        """SOLUSDT
D1
📉 Поддержка
Цена: 185.25"""
    ]
    
    print(f"\n🧪 Тестирование {len(test_messages)} сообщений:")
    
    for i, message in enumerate(test_messages, 1):
        print(f"\n{'='*20} ТЕСТ {i} {'='*20}")
        
        # Парсим сообщение
        signal_data = demo.parse_telegram_message(message)
        
        if signal_data:
            # Открываем график
            success = demo.open_tradingview_chart(signal_data)
            
            if success:
                print(f"🎉 Тест {i} пройден успешно!")
                # Небольшая пауза между открытиями
                import time
                time.sleep(3)
            else:
                print(f"❌ Ошибка в тесте {i}")
        else:
            print(f"❌ Парсинг в тесте {i} не удался")
    
    print(f"\n✅ Демонстрация завершена!")
    print("\n📖 Что было продемонстрировано:")
    print("   • Парсинг сообщений Telegram в различных форматах")
    print("   • Извлечение тикера, типа сигнала, цены и таймфрейма")
    print("   • Автоматическое открытие графиков в TradingView")
    print("   • Добавление уровней поддержки/сопротивления на графики")
    print("   • Включение индикаторов RSI и Volume")
    
    print(f"\n🔧 Для полной работы бота нужно настроить:")
    print("   • ID каналов Telegram в файле .env")
    print("   • Подключение к биржевым API для получения данных")
    print("   • Настройки торговых алгоритмов")

if __name__ == "__main__":
    main()
