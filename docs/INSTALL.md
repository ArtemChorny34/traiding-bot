# Инструкция по установке и настройке Trading Bot

## Предварительные требования

### 1. Python
Убедитесь, что у вас установлен Python 3.8 или выше:
```bash
python --version
# или
python3 --version
```

### 2. Git
Установите Git для клонирования репозитория:
```bash
git --version
```

## Установка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd trading-bot
```

### 2. Создание виртуального окружения
```bash
# Создание виртуального окружения
python -m venv venv

# Активация виртуального окружения
# Для Windows:
venv\Scripts\activate
# Для macOS/Linux:
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
pip install -r requirements.txt
```

## Настройка

### 1. Создание Telegram Bot

1. Откройте Telegram и найдите @BotFather
2. Отправьте команду `/newbot`
3. Следуйте инструкциям:
   - Введите имя бота (например, "My Trading Bot")
   - Введите username бота (должен заканчиваться на 'bot', например "my_trading_bot")
4. Сохраните полученный токен

### 2. Получение ID канала

1. Добавьте вашего бота в нужный канал
2. Отправьте любое сообщение в канал
3. Перейдите по ссылке:
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```
4. Найдите в ответе `chat_id` для вашего канала (обычно отрицательное число)

### 3. Создание файла конфигурации

1. Скопируйте пример конфигурации:
   ```bash
   cp env_example.txt .env
   ```

2. Отредактируйте файл `.env`:
   ```env
   # Telegram settings
   TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
   CHANNEL_1_ID=your_channel_1_id_here
   ADMIN_CHAT_ID=your_admin_chat_id_here

   # Trading settings
   EXCHANGE=bybit
   API_KEY=E5PNMtIGEkhCnbSn7H
   API_SECRET=D9T8KUSqizWClU64QJL5CSo6rOxZs0fwvwDi
   TESTNET=true

   # Strategy settings
   ALGORITHM_1_ENABLED=true
   MAX_OPEN_TRADES=3
   MAX_OPEN_CHARTS=5
   RISK_PER_TRADE=0.02

   # Pattern settings
   PATTERN_1_ENABLED=true
   PATTERN_2_ENABLED=true
   PATTERN_3_ENABLED=true

   # RSI settings
   RSI_PERIOD=14
   RSI_OVERBOUGHT=70
   RSI_OVERSOLD=30
   RSI_BREAKEVEN_OVERBOUGHT=40
   RSI_BREAKEVEN_OVERSOLD=60

   # Timeframe settings
   DEFAULT_TIMEFRAME=1h

   # Chart monitoring settings
   MAX_WAIT_TIME=24
   PRICE_DISTANCE_THRESHOLD=0.05

   # Take profit and stop loss settings
   DEFAULT_TP_MULTIPLIER=2.0
   BREAKEVEN_PERCENTAGE=0.60

   # Pattern 2 settings
   BREAKOUT_CANDLES_COUNT=2
   BREAKOUT_DISTANCE_PERCENTAGE=0.02
   RETURN_TO_LEVEL_TOLERANCE=0.01

   # Breakeven settings
   BREAKEVEN_ENABLED=true

   # Entry settings
   ENTRY_DELAY_CANDLES=1

   # Impulse detection
   IMPULSE_THRESHOLD=1.5

   # Divergence settings
   DIVERGENCE_ENABLED=true

   # Liquidity settings
   MIN_VOLUME_24H=1000000
   MAX_SPREAD_PERCENTAGE=0.5
   LIQUIDITY_CHECK_ENABLED=true
   ```

### 4. Настройка биржи (опционально)

Для реальной торговли вам понадобятся API ключи биржи:

1. Создайте аккаунт на выбранной бирже (например, Binance)
2. Перейдите в раздел API Management
3. Создайте новый API ключ с правами на торговлю
4. Сохраните API Key и Secret
5. Добавьте их в файл `.env`

**Важно**: Для тестирования используйте `TESTNET=true`

## Запуск

### 1. Тестовый запуск
```bash
python main.py
```

### 2. Проверка логов
Бот создает файл `trading_bot.log` с подробными логами:
```bash
tail -f trading_bot.log
```

### 3. Проверка уведомлений
Отправьте тестовое сообщение в канал, чтобы проверить работу бота.

## Настройки стратегии

### Основные параметры:

- **ALGORITHM_1_ENABLED**: Включение/выключение стратегии
- **PATTERN_1_ENABLED**: Паттерн отбоя (включен по умолчанию)
- **PATTERN_2_ENABLED**: Паттерн пробоя (включен по умолчанию)
- **PATTERN_3_ENABLED**: Паттерн ложного пробоя (включен по умолчанию)
- **BREAKEVEN_ENABLED**: Функция безубытка (включена по умолчанию)

### Управление рисками:

- **MAX_OPEN_TRADES**: Максимум одновременно открытых сделок (по умолчанию: 3)
- **MAX_OPEN_CHARTS**: Максимум одновременно открытых графиков (по умолчанию: 5)
- **RISK_PER_TRADE**: Риск на сделку в процентах от депозита (по умолчанию: 2%)

### RSI настройки:

- **RSI_PERIOD**: Период RSI (по умолчанию: 14)
- **RSI_OVERBOUGHT**: Уровень перекупленности (по умолчанию: 70)
- **RSI_OVERSOLD**: Уровень перепроданности (по умолчанию: 30)

## Устранение неполадок

### 1. Ошибка "TELEGRAM_BOT_TOKEN не установлен"
- Проверьте, что файл `.env` создан и содержит правильный токен
- Убедитесь, что токен скопирован полностью

### 2. Ошибка "Не указан ID канала"
- Проверьте, что `CHANNEL_1_ID` указан в файле `.env`
- Убедитесь, что бот добавлен в канал

### 3. Ошибки подключения к бирже
- Проверьте правильность API ключей
- Убедитесь, что `TESTNET=true` для тестирования
- Проверьте подключение к интернету

### 4. Ошибки импорта модулей
- Убедитесь, что виртуальное окружение активировано
- Переустановите зависимости: `pip install -r requirements.txt`

## Безопасность

1. **Никогда не делитесь API ключами**
2. **Используйте тестовую сеть для тестирования**
3. **Регулярно проверяйте логи**
4. **Начинайте с малых сумм**

## Поддержка

При возникновении проблем:
1. Проверьте логи в `trading_bot.log`
2. Убедитесь в правильности настройки `.env`
3. Проверьте подключение к интернету
4. Создайте issue в репозитории

## Обновления

Для обновления бота:
```bash
git pull origin main
pip install -r requirements.txt
``` 