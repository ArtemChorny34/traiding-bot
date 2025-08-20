#!/usr/bin/env python3
"""
Комплексный тест бота - токен настраивается через config.env
Тестирует извлечение массива данных, корректность парсинга и TradingView интеграцию
"""

import asyncio
import logging
import sys
import os
import json
import webbrowser
from datetime import datetime
from typing import List, Dict, Any
from urllib.parse import quote, urlparse, parse_qs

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

class ComprehensiveTelegramTest:
    """Комплексный тест Telegram бота с извлечением массива данных"""
    
    def __init__(self, bot_token: str):
        self.bot_token = bot_token
        self.telegram_handler: TelegramHandler = None
        self.trading_view: TradingViewIntegration = None
        self.extracted_data_array: List[Dict[str, Any]] = []
        self.test_results = {
            'parsing_tests': [],
            'tradingview_tests': [],
            'data_extraction_tests': [],
            'indicators_tests': [],
            'levels_tests': []
        }
        
    async def initialize(self):
        """Инициализация компонентов тестирования"""
        try:
            print("🔧 Инициализация тестовых компонентов...")
            
            # Устанавливаем токен в переменную окружения
            os.environ['TELEGRAM_BOT_TOKEN'] = self.bot_token
            
            # Инициализируем компоненты
            self.trading_view = TradingViewIntegration()
            self.telegram_handler = TelegramHandler(self.collect_signal_data)
            
            print("✅ Компоненты инициализированы успешно")
            
        except Exception as e:
            logger.error(f"Ошибка инициализации: {e}")
            raise
    
    async def collect_signal_data(self, signal: Signal):
        """Сбор данных сигналов в массив"""
        try:
            # Извлекаем все данные сигнала в структурированный массив
            signal_data = {
                'timestamp': signal.timestamp.isoformat(),
                'ticker': signal.ticker,
                'level_price': signal.level_price,
                'signal_type': signal.signal_type.value,
                'timeframe': signal.timeframe,
                'algorithm_type': signal.algorithm_type.value,
                'channel_id': signal.channel_id,
                'message_id': signal.message_id,
                'additional_info': signal.additional_info or {}
            }
            
            self.extracted_data_array.append(signal_data)
            
            print(f"📊 Данные добавлены в массив: {signal.ticker} - {signal.signal_type.value}")
            
        except Exception as e:
            logger.error(f"Ошибка сбора данных: {e}")
    
    def collect_signal_data_sync(self, signal: Signal):
        """Синхронная версия сбора данных сигналов в массив"""
        try:
            # Извлекаем все данные сигнала в структурированный массив
            signal_data = {
                'timestamp': signal.timestamp.isoformat(),
                'ticker': signal.ticker,
                'level_price': signal.level_price,
                'signal_type': signal.signal_type.value,
                'timeframe': signal.timeframe,
                'algorithm_type': signal.algorithm_type.value,
                'channel_id': signal.channel_id,
                'message_id': signal.message_id,
                'additional_info': signal.additional_info or {}
            }
            
            self.extracted_data_array.append(signal_data)
            
            print(f"📊 Данные добавлены в массив: {signal.ticker} - {signal.signal_type.value}")
            
        except Exception as e:
            logger.error(f"Ошибка сбора данных: {e}")
    
    def test_data_extraction_from_messages(self):
        """Тест извлечения массива данных из различных сообщений"""
        print("\n🧪 ТЕСТ 1: Извлечение массива данных из Telegram сообщений")
        print("=" * 70)
        
        # Расширенный набор тестовых сообщений
        test_messages = [
            {
                "name": "Полный формат с датой и временем",
                "text": """05.08.2025 по времени биржи в 19:51:49 UTC
Фьючерс: BTCUSDT
H4
📉 "Поддержка"
Цена: 42000""",
                "expected": {
                    "ticker": "BTCUSDT",
                    "signal_type": "support",
                    "price": 42000.0,
                    "timeframe": "H4"
                }
            },
            {
                "name": "Формат с запятой в цене",
                "text": """06.08.2025 по времени биржи в 10:30:15 UTC
Фьючерс: ETHUSDT
H1
📈 "Сопротивление"
Цена: 2850,75""",
                "expected": {
                    "ticker": "ETHUSDT",
                    "signal_type": "resistance",
                    "price": 2850.75,
                    "timeframe": "H1"
                }
            },
            {
                "name": "Краткий формат",
                "text": """SOLUSDT
D1
📉 Поддержка
Цена: 185.25""",
                "expected": {
                    "ticker": "SOLUSDT",
                    "signal_type": "support", 
                    "price": 185.25,
                    "timeframe": "D1"
                }
            },
            {
                "name": "Альтернативный формат тикера",
                "text": """Фьючерс: ADAUSDT
M30
📈 Сопротивление
Цена: 0.45""",
                "expected": {
                    "ticker": "ADAUSDT",
                    "signal_type": "resistance",
                    "price": 0.45,
                    "timeframe": "M30"
                }
            },
            {
                "name": "Формат с числом без десятичной части",
                "text": """DOGEUSDT
H4
📉 "Поддержка"
Цена: 1""",
                "expected": {
                    "ticker": "DOGEUSDT",
                    "signal_type": "support",
                    "price": 1.0,
                    "timeframe": "H4"
                }
            }
        ]
        
        successful_extractions = 0
        
        for i, test_case in enumerate(test_messages, 1):
            print(f"\n📝 Тест {i}: {test_case['name']}")
            print(f"   Сообщение: {test_case['text'][:50]}...")
            
            # Парсим сообщение
            signal = self.telegram_handler.parse_signal_message(
                test_case["text"], 
                f"test_channel_{i}", 
                i
            )
            
            if signal:
                # Добавляем в массив данных
                self.collect_signal_data_sync(signal)
                
                # Проверяем извлеченные данные
                checks = []
                
                # Проверка тикера
                ticker_ok = signal.ticker == test_case["expected"]["ticker"]
                checks.append(("Тикер", signal.ticker, test_case["expected"]["ticker"], ticker_ok))
                
                # Проверка типа сигнала
                type_ok = signal.signal_type.value == test_case["expected"]["signal_type"]
                checks.append(("Тип", signal.signal_type.value, test_case["expected"]["signal_type"], type_ok))
                
                # Проверка цены
                price_ok = abs(signal.level_price - test_case["expected"]["price"]) < 0.01
                checks.append(("Цена", signal.level_price, test_case["expected"]["price"], price_ok))
                
                # Проверка таймфрейма
                timeframe_ok = signal.timeframe == test_case["expected"]["timeframe"]
                checks.append(("Таймфрейм", signal.timeframe, test_case["expected"]["timeframe"], timeframe_ok))
                
                # Выводим результаты проверок
                all_passed = True
                for check_name, actual, expected, passed in checks:
                    status = "✅" if passed else "❌"
                    print(f"   {status} {check_name}: {actual} (ожидалось: {expected})")
                    if not passed:
                        all_passed = False
                
                if all_passed:
                    successful_extractions += 1
                    print(f"   🎉 Тест {i} ПРОЙДЕН")
                else:
                    print(f"   ❌ Тест {i} ПРОВАЛЕН")
                
                # Сохраняем результат теста
                self.test_results['data_extraction_tests'].append({
                    'test_name': test_case['name'],
                    'passed': all_passed,
                    'extracted_data': {
                        'ticker': signal.ticker,
                        'signal_type': signal.signal_type.value,
                        'price': signal.level_price,
                        'timeframe': signal.timeframe
                    }
                })
                
            else:
                print(f"   ❌ Парсинг не удался")
                self.test_results['data_extraction_tests'].append({
                    'test_name': test_case['name'],
                    'passed': False,
                    'error': 'Parsing failed'
                })
        
        print(f"\n📊 РЕЗУЛЬТАТ ИЗВЛЕЧЕНИЯ ДАННЫХ:")
        print(f"   Успешно извлечено: {successful_extractions}/{len(test_messages)}")
        print(f"   Массив данных содержит: {len(self.extracted_data_array)} записей")
        
        return successful_extractions == len(test_messages)
    
    def test_tradingview_integration(self):
        """Тест TradingView интеграции с автоматическим открытием графиков"""
        print("\n📊 ТЕСТ 2: TradingView интеграция - автоматическое открытие графиков")
        print("=" * 70)
        
        if not self.extracted_data_array:
            print("❌ Нет данных для тестирования TradingView")
            return False
        
        successful_openings = 0
        
        for i, data in enumerate(self.extracted_data_array, 1):
            print(f"\n📈 График {i}: {data['ticker']}")
            
            # Создаем сигнал из извлеченных данных
            signal = Signal(
                ticker=data['ticker'],
                level_price=data['level_price'],
                signal_type=SignalType.SUPPORT if data['signal_type'] == 'support' else SignalType.RESISTANCE,
                timeframe=data['timeframe'],
                algorithm_type=AlgorithmType.NEAR_LEVEL
            )
            
            # Открываем график
            success = self.trading_view.open_chart(signal)
            
            if success:
                successful_openings += 1
                print(f"   ✅ График открыт: {data['ticker']} - {data['signal_type']} на {data['level_price']}")
            else:
                print(f"   ❌ Ошибка открытия графика: {data['ticker']}")
            
            # Сохраняем результат
            self.test_results['tradingview_tests'].append({
                'ticker': data['ticker'],
                'success': success,
                'level_price': data['level_price'],
                'signal_type': data['signal_type']
            })
            
            # Пауза между открытиями
            import time
            time.sleep(2)
        
        print(f"\n📊 РЕЗУЛЬТАТ TRADINGVIEW ИНТЕГРАЦИИ:")
        print(f"   Успешно открыто графиков: {successful_openings}/{len(self.extracted_data_array)}")
        
        return successful_openings == len(self.extracted_data_array)
    
    def test_indicators_addition(self):
        """Тест автоматического добавления индикаторов RSI и Volume"""
        print("\n📈 ТЕСТ 3: Автоматическое добавление индикаторов RSI и Volume")
        print("=" * 70)
        
        if not self.extracted_data_array:
            print("❌ Нет данных для тестирования индикаторов")
            return False
        
        successful_indicators = 0
        
        for i, data in enumerate(self.extracted_data_array, 1):
            print(f"\n📊 Проверка индикаторов для {data['ticker']}:")
            
            # Создаем сигнал
            signal = Signal(
                ticker=data['ticker'],
                level_price=data['level_price'],
                signal_type=SignalType.SUPPORT if data['signal_type'] == 'support' else SignalType.RESISTANCE,
                timeframe=data['timeframe']
            )
            
            # Строим URL и проверяем наличие индикаторов
            timeframe_tv = self.trading_view._convert_timeframe_to_tv(signal.timeframe)
            url = self.trading_view._build_chart_url(signal.ticker, timeframe_tv, signal)
            
            # Проверяем наличие RSI
            rsi_present = "RSI@tv-basicstudies" in url
            volume_present = "Volume@tv-basicstudies" in url
            
            print(f"   RSI индикатор: {'✅' if rsi_present else '❌'}")
            print(f"   Volume индикатор: {'✅' if volume_present else '❌'}")
            
            if rsi_present and volume_present:
                successful_indicators += 1
                print(f"   🎉 Индикаторы добавлены корректно")
            else:
                print(f"   ❌ Ошибка в добавлении индикаторов")
            
            # Сохраняем результат
            self.test_results['indicators_tests'].append({
                'ticker': data['ticker'],
                'rsi_present': rsi_present,
                'volume_present': volume_present,
                'success': rsi_present and volume_present
            })
        
        print(f"\n📊 РЕЗУЛЬТАТ ДОБАВЛЕНИЯ ИНДИКАТОРОВ:")
        print(f"   Корректно добавлены: {successful_indicators}/{len(self.extracted_data_array)}")
        
        return successful_indicators == len(self.extracted_data_array)
    
    def test_horizontal_levels(self):
        """Тест отметки уровней поддержки/сопротивления горизонтальными линиями"""
        print("\n📏 ТЕСТ 4: Горизонтальные линии - отметка уровней поддержки/сопротивления")
        print("=" * 70)
        
        if not self.extracted_data_array:
            print("❌ Нет данных для тестирования уровней")
            return False
        
        successful_levels = 0
        
        for i, data in enumerate(self.extracted_data_array, 1):
            print(f"\n📐 Проверка уровней для {data['ticker']}:")
            
            # Создаем сигнал
            signal = Signal(
                ticker=data['ticker'],
                level_price=data['level_price'],
                signal_type=SignalType.SUPPORT if data['signal_type'] == 'support' else SignalType.RESISTANCE,
                timeframe=data['timeframe']
            )
            
            # Строим URL и проверяем параметры горизонтальных линий
            timeframe_tv = self.trading_view._convert_timeframe_to_tv(signal.timeframe)
            url = self.trading_view._build_chart_url(signal.ticker, timeframe_tv, signal)
            
            # Парсим URL для проверки параметров
            parsed_url = urlparse(url)
            params = parse_qs(parsed_url.query)
            
            # Проверяем наличие горизонтальной линии
            shape_present = 'shape' in params and 'horizontal_line' in params['shape']
            price_present = 'price' in params and str(data['level_price']) in str(params['price'])
            text_present = 'text' in params and data['signal_type'] in str(params['text'])
            
            print(f"   Горизонтальная линия: {'✅' if shape_present else '❌'}")
            print(f"   Цена уровня ({data['level_price']}): {'✅' if price_present else '❌'}")
            print(f"   Тип уровня ({data['signal_type']}): {'✅' if text_present else '❌'}")
            
            if shape_present and price_present and text_present:
                successful_levels += 1
                print(f"   🎉 Уровень отмечен корректно")
            else:
                print(f"   ❌ Ошибка в отметке уровня")
            
            # Сохраняем результат
            self.test_results['levels_tests'].append({
                'ticker': data['ticker'],
                'price': data['level_price'],
                'signal_type': data['signal_type'],
                'shape_present': shape_present,
                'price_present': price_present,
                'text_present': text_present,
                'success': shape_present and price_present and text_present
            })
        
        print(f"\n📊 РЕЗУЛЬТАТ ОТМЕТКИ УРОВНЕЙ:")
        print(f"   Корректно отмечены: {successful_levels}/{len(self.extracted_data_array)}")
        
        return successful_levels == len(self.extracted_data_array)
    
    def display_extracted_data_array(self):
        """Отображение извлеченного массива данных"""
        print("\n📋 ИЗВЛЕЧЕННЫЙ МАССИВ ДАННЫХ")
        print("=" * 70)
        
        if not self.extracted_data_array:
            print("❌ Массив данных пуст")
            return
        
        print(f"📊 Всего записей в массиве: {len(self.extracted_data_array)}\n")
        
        for i, data in enumerate(self.extracted_data_array, 1):
            print(f"📝 Запись {i}:")
            print(f"   🎯 Тикер: {data['ticker']}")
            print(f"   💰 Цена: {data['level_price']}")
            print(f"   📊 Тип: {data['signal_type']}")
            print(f"   ⏰ Таймфрейм: {data['timeframe']}")
            print(f"   🤖 Алгоритм: {data['algorithm_type']}")
            print(f"   📅 Время: {data['timestamp']}")
            print()
        
        # Сохраняем массив в JSON файл для дальнейшего анализа
        output_file = "/Users/artemblack/treiding bot/extracted_data_array.json"
        try:
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(self.extracted_data_array, f, ensure_ascii=False, indent=2)
            print(f"💾 Массив данных сохранен в файл: {output_file}")
        except Exception as e:
            print(f"❌ Ошибка сохранения файла: {e}")
    
    def generate_test_report(self):
        """Генерация итогового отчета по тестам"""
        print("\n📋 ИТОГОВЫЙ ОТЧЕТ ТЕСТИРОВАНИЯ")
        print("=" * 70)
        
        # Подсчет успешных тестов
        data_extraction_success = sum(1 for test in self.test_results['data_extraction_tests'] if test.get('passed', False))
        tradingview_success = sum(1 for test in self.test_results['tradingview_tests'] if test.get('success', False))
        indicators_success = sum(1 for test in self.test_results['indicators_tests'] if test.get('success', False))
        levels_success = sum(1 for test in self.test_results['levels_tests'] if test.get('success', False))
        
        total_tests = len(self.test_results['data_extraction_tests'])
        
        print(f"🤖 Токен: {self.bot_token[:20]}...")
        print(f"📊 Общее количество тестов: {total_tests}")
        print(f"📦 Записей в массиве данных: {len(self.extracted_data_array)}")
        print()
        
        print("📈 РЕЗУЛЬТАТЫ ПО КАТЕГОРИЯМ:")
        print(f"   1️⃣ Извлечение данных: {data_extraction_success}/{total_tests} ({'✅' if data_extraction_success == total_tests else '❌'})")
        print(f"   2️⃣ TradingView интеграция: {tradingview_success}/{total_tests} ({'✅' if tradingview_success == total_tests else '❌'})")
        print(f"   3️⃣ Индикаторы RSI/Volume: {indicators_success}/{total_tests} ({'✅' if indicators_success == total_tests else '❌'})")
        print(f"   4️⃣ Горизонтальные уровни: {levels_success}/{total_tests} ({'✅' if levels_success == total_tests else '❌'})")
        print()
        
        # Общий рейтинг
        total_success = data_extraction_success + tradingview_success + indicators_success + levels_success
        total_possible = total_tests * 4
        success_rate = (total_success / total_possible) * 100 if total_possible > 0 else 0
        
        print(f"🎯 ОБЩИЙ РЕЗУЛЬТАТ: {total_success}/{total_possible} ({success_rate:.1f}%)")
        
        if success_rate >= 90:
            print("🏆 ОТЛИЧНО! Все компоненты работают корректно")
        elif success_rate >= 75:
            print("✅ ХОРОШО! Большинство тестов пройдено")
        elif success_rate >= 50:
            print("⚠️ УДОВЛЕТВОРИТЕЛЬНО! Есть проблемы, требующие внимания")
        else:
            print("❌ ПЛОХО! Требуется серьезная доработка")
        
        # Сохраняем отчет
        report_file = "/Users/artemblack/treiding bot/test_report.json"
        try:
            report_data = {
                'timestamp': datetime.now().isoformat(),
                'bot_token': f"{self.bot_token[:20]}...",
                'total_tests': total_tests,
                'extracted_records': len(self.extracted_data_array),
                'success_rates': {
                    'data_extraction': f"{data_extraction_success}/{total_tests}",
                    'tradingview_integration': f"{tradingview_success}/{total_tests}",
                    'indicators': f"{indicators_success}/{total_tests}",
                    'levels': f"{levels_success}/{total_tests}"
                },
                'overall_success_rate': f"{success_rate:.1f}%",
                'detailed_results': self.test_results
            }
            
            with open(report_file, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, ensure_ascii=False, indent=2)
            print(f"\n💾 Подробный отчет сохранен в файл: {report_file}")
        except Exception as e:
            print(f"❌ Ошибка сохранения отчета: {e}")
    
    async def run_comprehensive_test(self):
        """Запуск комплексного теста"""
        print("🚀 ЗАПУСК КОМПЛЕКСНОГО ТЕСТА TELEGRAM БОТА")
        print("=" * 70)
        print(f"🤖 Токен: {self.bot_token[:20]}...")
        print(f"📅 Время: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        print("=" * 70)
        
        try:
            # Инициализация
            await self.initialize()
            
            # Последовательный запуск всех тестов
            test1_result = self.test_data_extraction_from_messages()
            test2_result = self.test_tradingview_integration()
            test3_result = self.test_indicators_addition()
            test4_result = self.test_horizontal_levels()
            
            # Отображение массива данных
            self.display_extracted_data_array()
            
            # Генерация итогового отчета
            self.generate_test_report()
            
            return all([test1_result, test2_result, test3_result, test4_result])
            
        except Exception as e:
            logger.error(f"Критическая ошибка в тестах: {e}")
            print(f"❌ КРИТИЧЕСКАЯ ОШИБКА: {e}")
            return False

def main():
    """Главная функция запуска комплексного теста"""
    # Указанный токен
    BOT_TOKEN = "your_test_bot_token_here"  # Используйте токен из config.env
    
    async def run_test():
        test = ComprehensiveTelegramTest(BOT_TOKEN)
        success = await test.run_comprehensive_test()
        
        print("\n" + "=" * 70)
        if success:
            print("🎉 ВСЕ ТЕСТЫ ПРОЙДЕНЫ УСПЕШНО!")
        else:
            print("⚠️ НЕКОТОРЫЕ ТЕСТЫ НЕ ПРОЙДЕНЫ!")
        print("=" * 70)
        
        return success
    
    # Запускаем тест
    try:
        result = asyncio.run(run_test())
        sys.exit(0 if result else 1)
    except KeyboardInterrupt:
        print("\n👋 Тест прерван пользователем")
        sys.exit(1)
    except Exception as e:
        logger.error(f"Ошибка запуска теста: {e}")
        print(f"❌ Ошибка: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
