# Инструкция по установке Trading Bot на VPS сервер

## 📋 Содержание
1. [Требования к VPS серверу](#требования-к-vps-серверу)
2. [Первоначальная настройка сервера](#первоначальная-настройка-сервера)
3. [Установка необходимых компонентов](#установка-необходимых-компонентов)
4. [Загрузка и настройка Trading Bot](#загрузка-и-настройка-trading-bot)
5. [Настройка автозапуска](#настройка-автозапуска)
6. [Мониторинг и логирование](#мониторинг-и-логирование)
7. [Безопасность](#безопасность)
8. [Резервное копирование](#резервное-копирование)
9. [Устранение неполадок](#устранение-неполадок)

---

## 🖥️ Требования к VPS серверу

### Минимальные требования:
- **OS**: Ubuntu 20.04+ / CentOS 8+ / Debian 11+
- **RAM**: 1 GB (рекомендуется 2 GB)
- **CPU**: 1 vCPU (рекомендуется 2 vCPU)
- **Диск**: 20 GB SSD
- **Интернет**: Стабильное подключение

### Рекомендуемые VPS провайдеры:
- DigitalOcean
- AWS EC2
- Google Cloud Platform
- Vultr
- Linode

---

## 🚀 Первоначальная настройка сервера

### 1. Подключение к серверу
```bash
ssh root@your_server_ip
```

### 2. Обновление системы
```bash
# Для Ubuntu/Debian
apt update && apt upgrade -y

# Для CentOS/RHEL
yum update -y
```

### 3. Создание пользователя для бота
```bash
# Создаем пользователя
useradd -m -s /bin/bash tradingbot

# Добавляем в группу sudo
usermod -aG sudo tradingbot

# Устанавливаем пароль
passwd tradingbot

# Переключаемся на пользователя
su - tradingbot
```

### 4. Настройка SSH (опционально)
```bash
# Создаем директорию для SSH ключей
mkdir -p ~/.ssh
chmod 700 ~/.ssh

# Копируем ваш публичный ключ в authorized_keys
# (выполните на локальной машине)
ssh-copy-id tradingbot@your_server_ip
```

---

## 🔧 Установка необходимых компонентов

### 1. Установка Python 3.8+
```bash
# Для Ubuntu/Debian
sudo apt install -y python3 python3-pip python3-venv python3-dev

# Для CentOS/RHEL
sudo yum install -y python3 python3-pip python3-devel

# Проверяем версию
python3 --version
```

### 2. Установка Git
```bash
# Для Ubuntu/Debian
sudo apt install -y git

# Для CentOS/RHEL
sudo yum install -y git
```

### 3. Установка дополнительных пакетов
```bash
# Для Ubuntu/Debian
sudo apt install -y curl wget htop nano screen tmux

# Для CentOS/RHEL
sudo yum install -y curl wget htop nano screen tmux
```

---

## 📦 Загрузка и настройка Trading Bot

### 1. Клонирование репозитория
```bash
cd /home/tradingbot
git clone <your-repository-url> trading-bot
cd trading-bot
```

**Альтернативный способ - загрузка файлов:**
```bash
# Если репозитория нет, создаем директорию и загружаем файлы
mkdir -p /home/tradingbot/trading-bot
cd /home/tradingbot/trading-bot

# Загружаем файлы через SCP с локальной машины
# scp -r /path/to/local/trading-bot/* tradingbot@your_server_ip:/home/tradingbot/trading-bot/
```

### 2. Создание виртуального окружения
```bash
cd /home/tradingbot/trading-bot
python3 -m venv venv
source venv/bin/activate
```

### 3. Установка зависимостей
```bash
# Для Python 3.8
pip install -r requirements_py38.txt

# Для Python 3.9+
pip install -r requirements.txt
```

### 4. Настройка конфигурации
```bash
# Копируем пример конфигурации
cp env_example.txt .env

# Редактируем конфигурацию
nano .env
```

**Настройте следующие параметры в `.env`:**
```env
# Telegram settings
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
ADMIN_CHAT_ID=7914274107

# Trading settings
EXCHANGE=bybit
API_KEY=E5PNMtIGEkhCnbSn7H
API_SECRET=D9T8KUSqizWClU64QJL5CSo6rOxZs0fwvwDi
TESTNET=true

# Strategy settings
ALGORITHM_1_ENABLED=true
MAX_OPEN_TRADES=3
RISK_PER_TRADE=0.02
```

### 5. Тестовый запуск
```bash
# Активируем виртуальное окружение
source venv/bin/activate

# Запускаем бота для проверки
python3 main.py
```

Если все работает корректно, остановите бота (Ctrl+C) и переходите к настройке автозапуска.

---

## ⚙️ Настройка автозапуска

### Вариант 1: Systemd Service (Рекомендуется)

#### 1. Создание service файла
```bash
sudo nano /etc/systemd/system/trading-bot.service
```

#### 2. Содержимое service файла
```ini
[Unit]
Description=Trading Bot Service
After=network.target
Wants=network.target

[Service]
Type=simple
User=tradingbot
Group=tradingbot
WorkingDirectory=/home/tradingbot/trading-bot
Environment=PATH=/home/tradingbot/trading-bot/venv/bin
ExecStart=/home/tradingbot/trading-bot/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
```

#### 3. Активация сервиса
```bash
# Перезагружаем systemd
sudo systemctl daemon-reload

# Включаем автозапуск
sudo systemctl enable trading-bot.service

# Запускаем сервис
sudo systemctl start trading-bot.service

# Проверяем статус
sudo systemctl status trading-bot.service
```

#### 4. Команды управления сервисом
```bash
# Запуск
sudo systemctl start trading-bot

# Остановка
sudo systemctl stop trading-bot

# Перезапуск
sudo systemctl restart trading-bot

# Статус
sudo systemctl status trading-bot

# Логи
sudo journalctl -u trading-bot -f
```

### Вариант 2: Supervisor

#### 1. Установка Supervisor
```bash
# Для Ubuntu/Debian
sudo apt install -y supervisor

# Для CentOS/RHEL
sudo yum install -y supervisor
```

#### 2. Создание конфигурации
```bash
sudo nano /etc/supervisor/conf.d/trading-bot.conf
```

#### 3. Содержимое конфигурации
```ini
[program:trading-bot]
command=/home/tradingbot/trading-bot/venv/bin/python main.py
directory=/home/tradingbot/trading-bot
user=tradingbot
autostart=true
autorestart=true
startsecs=10
startretries=3
stdout_logfile=/var/log/trading-bot.log
stderr_logfile=/var/log/trading-bot-error.log
```

#### 4. Применение конфигурации
```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start trading-bot
```

---

## 📊 Мониторинг и логирование

### 1. Просмотр логов
```bash
# Логи бота
tail -f /home/tradingbot/trading-bot/trading_bot.log

# Системные логи (если используется systemd)
sudo journalctl -u trading-bot -f

# Логи с фильтрацией по уровню
sudo journalctl -u trading-bot -p err -f
```

### 2. Мониторинг ресурсов
```bash
# Использование CPU и памяти
htop

# Дисковое пространство
df -h

# Сетевые соединения
netstat -tulpn | grep python
```

### 3. Ротация логов
```bash
sudo nano /etc/logrotate.d/trading-bot
```

```bash
/home/tradingbot/trading-bot/trading_bot.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
```

### 4. Настройка уведомлений
Создайте скрипт для мониторинга:
```bash
nano /home/tradingbot/monitor.sh
```

```bash
#!/bin/bash
SERVICE_NAME="trading-bot"

if ! systemctl is-active --quiet $SERVICE_NAME; then
    echo "Trading Bot is down! Restarting..."
    sudo systemctl restart $SERVICE_NAME
    
    # Отправка уведомления в Telegram (опционально)
    curl -X POST "https://api.telegram.org/bot$TELEGRAM_BOT_TOKEN/sendMessage" \
    -d chat_id=7914274107 \
    -d text="⚠️ Trading Bot был перезапущен на сервере $(hostname)"
fi
```

```bash
chmod +x /home/tradingbot/monitor.sh

# Добавляем в crontab для проверки каждые 5 минут
crontab -e
```

```bash
*/5 * * * * /home/tradingbot/monitor.sh
```

---

## 🔐 Безопасность

### 1. Настройка файрвола
```bash
# Для Ubuntu/Debian (ufw)
sudo ufw enable
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow ssh
sudo ufw allow 443/tcp
sudo ufw allow 80/tcp

# Для CentOS/RHEL (firewalld)
sudo systemctl enable firewalld
sudo systemctl start firewalld
sudo firewall-cmd --permanent --add-service=ssh
sudo firewall-cmd --permanent --add-service=http
sudo firewall-cmd --permanent --add-service=https
sudo firewall-cmd --reload
```

### 2. Защита SSH
```bash
sudo nano /etc/ssh/sshd_config
```

Измените следующие параметры:
```bash
Port 2222                    # Изменить порт SSH
PermitRootLogin no          # Запретить вход под root
PasswordAuthentication no   # Только ключи SSH
MaxAuthTries 3              # Максимум 3 попытки входа
```

```bash
sudo systemctl restart sshd
```

### 3. Установка Fail2Ban
```bash
# Для Ubuntu/Debian
sudo apt install -y fail2ban

# Для CentOS/RHEL
sudo yum install -y fail2ban

sudo systemctl enable fail2ban
sudo systemctl start fail2ban
```

### 4. Защита конфигурационных файлов
```bash
# Ограничиваем доступ к .env файлу
chmod 600 /home/tradingbot/trading-bot/.env
chown tradingbot:tradingbot /home/tradingbot/trading-bot/.env
```

---

## 💾 Резервное копирование

### 1. Скрипт резервного копирования
```bash
nano /home/tradingbot/backup.sh
```

```bash
#!/bin/bash
BACKUP_DIR="/home/tradingbot/backups"
DATE=$(date +%Y%m%d_%H%M%S)
BOT_DIR="/home/tradingbot/trading-bot"

mkdir -p $BACKUP_DIR

# Создаем архив
tar -czf $BACKUP_DIR/trading-bot-backup-$DATE.tar.gz \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    $BOT_DIR

# Удаляем старые бэкапы (старше 30 дней)
find $BACKUP_DIR -name "trading-bot-backup-*.tar.gz" -mtime +30 -delete

echo "Backup created: trading-bot-backup-$DATE.tar.gz"
```

```bash
chmod +x /home/tradingbot/backup.sh

# Автоматическое резервное копирование каждый день в 3:00
crontab -e
```

```bash
0 3 * * * /home/tradingbot/backup.sh
```

### 2. Синхронизация с облаком (опционально)
```bash
# Установка rclone для синхронизации с облачными хранилищами
curl https://rclone.org/install.sh | sudo bash

# Настройка (следуйте инструкциям)
rclone config

# Добавление в скрипт backup.sh
rclone copy $BACKUP_DIR remote:trading-bot-backups/
```

---

## 🔧 Устранение неполадок

### 1. Проблемы с запуском

**Ошибка: ModuleNotFoundError**
```bash
# Убедитесь, что виртуальное окружение активировано
source /home/tradingbot/trading-bot/venv/bin/activate
pip install -r requirements_py38.txt
```

**Ошибка: Permission denied**
```bash
# Проверьте права доступа
ls -la /home/tradingbot/trading-bot/
chown -R tradingbot:tradingbot /home/tradingbot/trading-bot/
chmod +x /home/tradingbot/trading-bot/main.py
```

### 2. Проблемы с сетью

**Ошибка подключения к Telegram**
```bash
# Проверьте интернет соединение
curl -I https://api.telegram.org

# Проверьте DNS
nslookup api.telegram.org

# Проверьте файрвол
sudo ufw status
```

**Ошибка подключения к бирже**
```bash
# Проверьте подключение к Bybit
curl -I https://api.bybit.com

# Проверьте API ключи в .env файле
cat /home/tradingbot/trading-bot/.env | grep API
```

### 3. Проблемы с производительностью

**Высокое использование CPU/памяти**
```bash
# Мониторинг процессов
top -u tradingbot

# Проверка логов на ошибки
tail -f /home/tradingbot/trading-bot/trading_bot.log | grep ERROR

# Перезапуск сервиса
sudo systemctl restart trading-bot
```

### 4. Восстановление из резервной копии
```bash
# Остановка сервиса
sudo systemctl stop trading-bot

# Восстановление файлов
cd /home/tradingbot
tar -xzf backups/trading-bot-backup-YYYYMMDD_HHMMSS.tar.gz

# Восстановление зависимостей
cd trading-bot
source venv/bin/activate
pip install -r requirements_py38.txt

# Запуск сервиса
sudo systemctl start trading-bot
```

---

## 📞 Полезные команды

### Быстрая диагностика
```bash
# Статус всех сервисов
sudo systemctl status trading-bot

# Последние 50 строк логов
sudo journalctl -u trading-bot -n 50

# Мониторинг в реальном времени
sudo journalctl -u trading-bot -f

# Проверка подключений
netstat -tulpn | grep python

# Использование ресурсов
ps aux | grep python
```

### Управление сервисом
```bash
# Полный перезапуск
sudo systemctl daemon-reload
sudo systemctl restart trading-bot

# Обновление кода
cd /home/tradingbot/trading-bot
git pull origin main
sudo systemctl restart trading-bot
```

---

## 🎯 Финальная проверка

После завершения установки выполните финальную проверку:

1. **Проверка автозапуска:**
   ```bash
   sudo reboot
   # После перезагрузки проверьте:
   sudo systemctl status trading-bot
   ```

2. **Проверка логов:**
   ```bash
   tail -f /home/tradingbot/trading-bot/trading_bot.log
   ```

3. **Проверка Telegram уведомлений:**
   - Отправьте тестовое сообщение в канал
   - Проверьте, что бот реагирует

4. **Проверка подключения к бирже:**
   - Убедитесь, что в логах есть "Подключение к bybit установлено"

---

## ✅ Готово!

Ваш Trading Bot теперь полностью настроен и работает на VPS сервере в продакшн режиме!

### Что дальше:
- Мониторьте логи первые дни работы
- Настройте дополнительные уведомления
- Регулярно проверяйте резервные копии
- Обновляйте систему и зависимости

### Поддержка:
- Проверяйте логи: `tail -f /home/tradingbot/trading-bot/trading_bot.log`
- Статус сервиса: `sudo systemctl status trading-bot`
- Мониторинг: `htop` и `df -h`

**Удачной торговли! 🚀📈**
