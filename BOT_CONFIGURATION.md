# Bot Configuration Guide

## Available Bots

This project supports three different Telegram bots, each with a specific purpose:

### 1. Quantum2Trading_bot (Bot 1)
- **Purpose**: Сигналы около уровня (Signals near level)
- **Token**: `8238899846:AAFZYNB9s5BKG28UC2BaLNUEBD1iIBYphn8`
- **Telegram**: https://t.me/Quantum2Trading_bot
- **Configuration**: `config.env.bot1`
- **Algorithm**: ALGORITHM_1_ENABLED=true, ALGORITHM_2_ENABLED=false

### 2. Quantum2Trading2_bot (Bot 2)  
- **Purpose**: Сигналы движения к уровню (Signals movement to level)
- **Token**: `7744441552:AAG7ZanCovveqyqXZAfRmiO0SOdCgvilkiA`
- **Telegram**: https://t.me/Quantum2Trading2_bot
- **Configuration**: `config.env.bot2`
- **Algorithm**: ALGORITHM_1_ENABLED=false, ALGORITHM_2_ENABLED=true
- **Особенность**: График открывается ТОЛЬКО после достижения RSI зон (70/30)

### 3. Quantum2Rise_bot (Bot 3)
- **Purpose**: Канал уведомлений для Bot 2 (Notification channel for Bot 2)
- **Token**: `8258176531:AAHps1w2A5cKnYNLOGEaIMW1EPG7GFZpE6Y`
- **Telegram**: https://t.me/Quantum2Rise_bot
- **Configuration**: `config.env.bot3`
- **Назначение**: Отправка уведомлений о всех событиях Bot 2

**Уведомления отправляются при:**
1. **🎯 Открытии графика** - при достижении зоны перекупленности (RSI ≥70) или перепроданности (RSI ≤30) в зависимости от направления движения. Это "зона принятия решения"
2. **📈 Открытии сделки** - при входе в позицию по пинбару/поглощению
3. **⚖️ Фиксации безубытка** - при переводе сделки в безубыток
4. **💰 Закрытии сделки** - стоп-лосс или тейк-профит с указанием результата в валюте депозита

## Setup Instructions

### Method 1: Using Setup Script
```bash
python3 setup_bot_config.py [bot_number]
```

Examples:
```bash
python3 setup_bot_config.py 1  # Setup Bot 1 (near level signals)
python3 setup_bot_config.py 2  # Setup Bot 2 (movement to level)
python3 setup_bot_config.py 3  # Setup Bot 3 (notifications)
```

### Method 2: Manual Setup
Copy the desired configuration to the main config file:
```bash
cp config.env.bot1 config.env  # For Bot 1
cp config.env.bot2 config.env  # For Bot 2  
cp config.env.bot3 config.env  # For Bot 3
```

## Configuration Files

- `config.env.example` - Template with all available options
- `config.env.bot1` - Configuration for Quantum2Trading_bot
- `config.env.bot2` - Configuration for Quantum2Trading2_bot
- `config.env.bot3` - Configuration for Quantum2Rise_bot
- `config.env` - Active configuration (copy from one of the above)

## Important Settings

### Common Settings
- `ADMIN_CHAT_ID=7914274107` - Admin chat for all bots
- `TESTNET=true` - Use testnet for safe testing
- `RISK_PER_TRADE=0.02` - 2% risk per trade
- **Note**: Channel monitoring has been removed - bots now only respond to admin messages

### Algorithm Differences
- **Bot 1**: Сигналы около уровня - график открывается сразу, требует импульсный подход
- **Bot 2**: Сигналы движения к уровню - пассивное отслеживание до RSI зон, затем открытие графика
- **Bot 3**: Отправляет уведомления о всех торговых событиях

## Алгоритм работы бота

### Источник сигналов
- **Канал**: My Trading Bot (Quantum2Trading_bot)
- **Telegram**: https://t.me/Quantum2Trading_bot
- **Token**: `8238899846:AAFZYNB9s5BKG28UC2BaLNUEBD1iIBYphn8`
- **Тип**: Сигналы около уровня

### Процесс работы
1. **Чтение сообщений** - Бот читает сообщения и извлекает:
   - Тикер (например, ARUSDT)
   - Уровень (цена: 7,78)
   - Тип сигнала ("Сопротивление")
   - Таймфрейм

2. **Открытие TradingView**:
   - Открывает график указанного тикера
   - Устанавливает нужный таймфрейм
   - Рисует уровень на основе цены
   - Добавляет индикаторы RSI и объёмы

3. **Анализ паттернов** (Паттерн №1 - Отбой):
   - Ожидает пинбар или свечу поглощения
   - Тело сигнальной свечи должно касаться уровня
   - Вход только на следующей свече
   - Отмена при движении против ожидания

### Настройки паттернов
```env
PATTERN_1_ENABLED=true   # Отбой (основной)
PATTERN_2_ENABLED=true   # Пробой  
PATTERN_3_ENABLED=true   # Ложный пробой
ENTRY_DELAY_CANDLES=1    # Вход на следующей свече
```

## Next Steps

1. Choose which bot you want to run
2. Run the setup script or copy the configuration manually
3. Update the API keys in `config.env`:
   - `API_KEY=E5PNMtIGEkhCnbSn7H`
   - `API_SECRET=D9T8KUSqizWClU64QJL5CSo6rOxZs0fwvwDi`
4. Admin chat ID is already configured:
   - `ADMIN_CHAT_ID=7914274107`
5. Run your trading bot

## Running Multiple Bots

If you want to run multiple bots simultaneously, you can:
1. Create separate directories for each bot
2. Copy the project to each directory
3. Use different configuration files in each directory
4. Run each bot in its own directory
