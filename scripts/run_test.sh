#!/bin/bash

# Скрипт быстрого запуска тестов с указанным токеном
# TELEGRAM_BOT_TOKEN настраивается через config.env

echo "🤖 Запуск тестов Telegram Bot + TradingView"
echo "============================================"
echo "📱 Token: Настраивается через config.env"
echo ""

# Переходим в директорию проекта
cd "/Users/artemblack/treiding bot"

echo "🚀 Выберите тест для запуска:"
echo "1. Быстрая демонстрация (рекомендуется)"
echo "2. Полный тест"
echo "3. Показать информацию о проекте"
echo ""

read -p "Введите номер (1-3): " choice

case $choice in
    1)
        echo "🎯 Запуск быстрой демонстрации..."
        echo ""
        python3 quick_demo.py
        ;;
    2)
        echo "🔬 Запуск полного теста..."
        echo ""
        python3 test_telegram_tradingview.py
        ;;
    3)
        echo "📖 Информация о проекте:"
        echo ""
        echo "📁 Основные файлы:"
        ls -la *.py | head -10
        echo ""
        echo "📄 Документация:"
        ls -la *.md
        echo ""
        echo "⚙️  Конфигурация:"
        ls -la *.txt *.toml
        ;;
    *)
        echo "❌ Неверный выбор. Используйте 1, 2 или 3"
        exit 1
        ;;
esac

echo ""
echo "✅ Готово!"
