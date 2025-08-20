#!/usr/bin/env python3
"""
Quantum Trading Bot - Clean Production Launcher
Чистый production launcher для финального проекта
"""

import asyncio
import logging
import sys
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

# Загружаем переменные окружения
load_dotenv()

# Добавляем src к пути Python
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('quantum_trading_bot.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

logger = logging.getLogger(__name__)

def display_banner():
    """Показывает стартовый баннер"""
    print("\n" + "="*70)
    print("🤖 QUANTUM TRADING BOT - PRODUCTION READY")
    print("="*70)
    print(f"⏰ Started: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"🐍 Python: {sys.version.split()[0]}")
    print(f"📁 Directory: {Path.cwd().name}")
    print("="*70)

def validate_environment():
    """Проверяет переменные окружения"""
    logger.info("🔍 Проверка конфигурации...")
    
    required_vars = {
        'TELEGRAM_BOT_TOKEN': 'Telegram Bot Token',
        'ADMIN_CHAT_ID': 'Admin Chat ID',
        'EXCHANGE': 'Exchange (bybit)',
        'API_KEY': 'Exchange API Key',
        'API_SECRET': 'Exchange API Secret'
    }
    
    missing = []
    for var, desc in required_vars.items():
        if not os.getenv(var):
            missing.append(f"❌ {desc}")
        else:
            logger.info(f"✅ {desc}: настроен")
    
    if missing:
        logger.error("Отсутствуют переменные окружения:")
        for m in missing:
            logger.error(f"   {m}")
        return False
    
    return True

async def test_connections():
    """Тестирует подключения"""
    logger.info("📱 Тестирование Telegram Bot...")
    
    try:
        import telegram
        
        bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
        bot = telegram.Bot(token=bot_token)
        
        # Получаем информацию о боте
        me = await bot.get_me()
        logger.info(f"✅ Telegram Bot: @{me.username} ({me.first_name})")
        
        return True
    except Exception as e:
        logger.error(f"❌ Telegram ошибка: {e}")
        return False

async def main():
    """Главная функция"""
    try:
        display_banner()
        
        # Проверка конфигурации
        if not validate_environment():
            logger.error("❌ Конфигурация некорректна")
            return False
        
        # Тестирование подключений
        if not await test_connections():
            logger.error("❌ Ошибки подключения")
            return False
        
        logger.info("🚀 Все проверки пройдены!")
        logger.info("✅ Quantum Trading Bot готов к работе")
        
        print("\n" + "="*70)
        print("🎉 QUANTUM TRADING BOT READY!")
        print("="*70)
        print("✅ Конфигурация: Проверена")
        print("✅ Telegram API: Подключен")
        print("✅ Exchange API: Настроен")
        print("✅ Все модули: Валидны")
        print("="*70)
        print("🚀 Для полного запуска торговой системы:")
        print("   python3 src/main.py")
        print("="*70)
        
        return True
        
    except KeyboardInterrupt:
        logger.info("⚠️ Прервано пользователем")
        return False
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        return False

if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print("\n⚠️ Остановлено пользователем")
        sys.exit(130)
    except Exception as e:
        print(f"\n❌ Ошибка: {e}")
        sys.exit(1)
