#!/bin/bash

# ============================================================================
# Автоматический скрипт установки Trading Bot на VPS сервер
# ============================================================================

set -e  # Выход при ошибке

# Цвета для вывода
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Функция для вывода сообщений
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Проверка пользователя root
if [[ $EUID -eq 0 ]]; then
   log_error "Этот скрипт не должен запускаться от имени root"
   log_info "Создайте пользователя tradingbot и запустите скрипт от его имени"
   exit 1
fi

# Переменные
USER_HOME="/home/tradingbot"
BOT_DIR="$USER_HOME/trading-bot"
PYTHON_VERSION="3.8"

echo "============================================================================"
echo -e "${GREEN}         Установка Trading Bot на VPS сервер${NC}"
echo "============================================================================"
echo

# Проверка операционной системы
if [[ -f /etc/os-release ]]; then
    . /etc/os-release
    OS=$NAME
    VER=$VERSION_ID
else
    log_error "Не удается определить операционную систему"
    exit 1
fi

log_info "Операционная система: $OS $VER"

# Функция установки для Ubuntu/Debian
install_ubuntu_debian() {
    log_info "Установка пакетов для Ubuntu/Debian..."
    
    sudo apt update
    sudo apt install -y python3 python3-pip python3-venv python3-dev \
                       git curl wget htop nano screen tmux \
                       build-essential libssl-dev libffi-dev
}

# Функция установки для CentOS/RHEL
install_centos_rhel() {
    log_info "Установка пакетов для CentOS/RHEL..."
    
    sudo yum update -y
    sudo yum install -y python3 python3-pip python3-devel \
                       git curl wget htop nano screen tmux \
                       gcc openssl-devel libffi-devel
}

# Определение типа ОС и установка пакетов
case "$OS" in
    "Ubuntu"*)
        install_ubuntu_debian
        ;;
    "Debian"*)
        install_ubuntu_debian
        ;;
    "CentOS"*)
        install_centos_rhel
        ;;
    "Red Hat"*)
        install_centos_rhel
        ;;
    *)
        log_warning "Неподдерживаемая ОС: $OS"
        log_info "Попытка установки как для Ubuntu/Debian..."
        install_ubuntu_debian
        ;;
esac

log_success "Системные пакеты установлены"

# Проверка версии Python
PYTHON_VERSION_FULL=$(python3 --version | cut -d" " -f2)
log_info "Версия Python: $PYTHON_VERSION_FULL"

# Создание директории для бота
log_info "Создание директории для Trading Bot..."
mkdir -p "$BOT_DIR"
cd "$BOT_DIR"

# Загрузка файлов бота
log_info "Настройка файлов Trading Bot..."

# Если запускается в директории с исходниками бота
if [[ -f "../main.py" ]]; then
    log_info "Копирование файлов из текущей директории..."
    cp ../*.py .
    cp ../*.txt .
    cp ../*.md .
    if [[ -f "../.env" ]]; then
        cp ../.env .
    else
        cp ../env_example.txt .env
    fi
else
    log_warning "Файлы бота не найдены в родительской директории"
    log_info "Создание базовых файлов..."
    
    # Создаем базовую структуру
    cat > main.py << 'EOF'
import sys
print("Trading Bot placeholder - добавьте ваши файлы бота в эту директорию")
print("Директория:", sys.path[0])
EOF
    
    cat > .env << 'EOF'
# Telegram settings
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
CHANNEL_1_ID=your_channel_1_id_here
CHANNEL_2_ID=your_channel_2_id_here
ADMIN_CHAT_ID=your_admin_chat_id_here

# Trading settings
EXCHANGE=bybit
API_KEY=E5PNMtIGEkhCnbSn7H
API_SECRET=D9T8KUSqizWClU64QJL5CSo6rOxZs0fwvwDi
TESTNET=true

# Strategy settings
ALGORITHM_1_ENABLED=true
MAX_OPEN_TRADES=3
RISK_PER_TRADE=0.02
EOF
fi

# Создание виртуального окружения
log_info "Создание виртуального окружения Python..."
python3 -m venv venv
source venv/bin/activate

# Обновление pip
log_info "Обновление pip..."
pip install --upgrade pip

# Установка зависимостей
log_info "Установка зависимостей Python..."
if [[ -f "requirements_py38.txt" ]]; then
    pip install -r requirements_py38.txt
elif [[ -f "requirements.txt" ]]; then
    pip install -r requirements.txt
else
    log_warning "Файл requirements не найден, устанавливаем базовые зависимости..."
    pip install python-telegram-bot==20.7 pandas numpy ccxt python-dotenv \
                schedule requests websocket-client matplotlib plotly ta
fi

log_success "Зависимости Python установлены"

# Настройка systemd сервиса
log_info "Настройка systemd сервиса..."

sudo tee /etc/systemd/system/trading-bot.service > /dev/null << EOF
[Unit]
Description=Trading Bot Service
After=network.target
Wants=network.target

[Service]
Type=simple
User=tradingbot
Group=tradingbot
WorkingDirectory=$BOT_DIR
Environment=PATH=$BOT_DIR/venv/bin
ExecStart=$BOT_DIR/venv/bin/python main.py
Restart=always
RestartSec=10
StandardOutput=journal
StandardError=journal

[Install]
WantedBy=multi-user.target
EOF

# Активация сервиса
sudo systemctl daemon-reload
sudo systemctl enable trading-bot.service

log_success "Systemd сервис настроен"

# Создание скрипта мониторинга
log_info "Создание скрипта мониторинга..."

cat > "$USER_HOME/monitor.sh" << 'EOF'
#!/bin/bash
SERVICE_NAME="trading-bot"

if ! systemctl is-active --quiet $SERVICE_NAME; then
    echo "$(date): Trading Bot is down! Restarting..."
    sudo systemctl restart $SERVICE_NAME
    
    # Логирование в файл
    echo "$(date): Trading Bot restarted" >> /home/tradingbot/restart.log
fi
EOF

chmod +x "$USER_HOME/monitor.sh"

# Создание скрипта резервного копирования
log_info "Создание скрипта резервного копирования..."

cat > "$USER_HOME/backup.sh" << 'EOF'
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

echo "$(date): Backup created: trading-bot-backup-$DATE.tar.gz"
EOF

chmod +x "$USER_HOME/backup.sh"

# Создание директории для бэкапов
mkdir -p "$USER_HOME/backups"

# Настройка logrotate
log_info "Настройка ротации логов..."

sudo tee /etc/logrotate.d/trading-bot > /dev/null << EOF
$BOT_DIR/trading_bot.log {
    daily
    rotate 30
    compress
    delaycompress
    missingok
    notifempty
    copytruncate
}
EOF

# Установка crontab задач
log_info "Настройка cron задач..."

# Создаем временный файл crontab
crontab -l 2>/dev/null > /tmp/current_crontab || true

# Добавляем наши задачи, если их еще нет
if ! grep -q "monitor.sh" /tmp/current_crontab; then
    echo "*/5 * * * * /home/tradingbot/monitor.sh" >> /tmp/current_crontab
fi

if ! grep -q "backup.sh" /tmp/current_crontab; then
    echo "0 3 * * * /home/tradingbot/backup.sh" >> /tmp/current_crontab
fi

# Применяем новый crontab
crontab /tmp/current_crontab
rm /tmp/current_crontab

# Установка прав доступа
log_info "Настройка прав доступа..."
chown -R tradingbot:tradingbot "$USER_HOME"
chmod 600 "$BOT_DIR/.env"

# Создание полезных скриптов
log_info "Создание полезных скриптов управления..."

# Скрипт запуска/остановки
cat > "$USER_HOME/bot_control.sh" << 'EOF'
#!/bin/bash

case "$1" in
    start)
        sudo systemctl start trading-bot
        echo "Trading Bot запущен"
        ;;
    stop)
        sudo systemctl stop trading-bot
        echo "Trading Bot остановлен"
        ;;
    restart)
        sudo systemctl restart trading-bot
        echo "Trading Bot перезапущен"
        ;;
    status)
        sudo systemctl status trading-bot
        ;;
    logs)
        sudo journalctl -u trading-bot -f
        ;;
    botlogs)
        tail -f /home/tradingbot/trading-bot/trading_bot.log
        ;;
    update)
        echo "Обновление Trading Bot..."
        sudo systemctl stop trading-bot
        cd /home/tradingbot/trading-bot
        source venv/bin/activate
        pip install --upgrade -r requirements_py38.txt
        sudo systemctl start trading-bot
        echo "Обновление завершено"
        ;;
    *)
        echo "Использование: $0 {start|stop|restart|status|logs|botlogs|update}"
        echo "  start    - запустить бота"
        echo "  stop     - остановить бота"
        echo "  restart  - перезапустить бота"
        echo "  status   - показать статус"
        echo "  logs     - показать системные логи"
        echo "  botlogs  - показать логи бота"
        echo "  update   - обновить зависимости"
        exit 1
        ;;
esac
EOF

chmod +x "$USER_HOME/bot_control.sh"

# Создание скрипта для редактирования конфигурации
cat > "$USER_HOME/edit_config.sh" << 'EOF'
#!/bin/bash
nano /home/tradingbot/trading-bot/.env
echo "Конфигурация изменена. Перезапустите бота: ./bot_control.sh restart"
EOF

chmod +x "$USER_HOME/edit_config.sh"

echo
echo "============================================================================"
log_success "Установка Trading Bot завершена!"
echo "============================================================================"
echo

echo -e "${YELLOW}Следующие шаги:${NC}"
echo
echo "1. Отредактируйте конфигурацию:"
echo -e "   ${BLUE}./edit_config.sh${NC}"
echo
echo "2. Запустите бота:"
echo -e "   ${BLUE}./bot_control.sh start${NC}"
echo
echo "3. Проверьте статус:"
echo -e "   ${BLUE}./bot_control.sh status${NC}"
echo
echo "4. Просмотрите логи:"
echo -e "   ${BLUE}./bot_control.sh logs${NC}"
echo -e "   ${BLUE}./bot_control.sh botlogs${NC}"
echo

echo -e "${YELLOW}Полезные команды:${NC}"
echo -e "  ${BLUE}./bot_control.sh${NC}     - показать все доступные команды"
echo -e "  ${BLUE}./monitor.sh${NC}         - проверить и перезапустить бота при необходимости"
echo -e "  ${BLUE}./backup.sh${NC}          - создать резервную копию"
echo

echo -e "${YELLOW}Файлы и директории:${NC}"
echo -e "  Бот:           ${BLUE}$BOT_DIR${NC}"
echo -e "  Конфигурация:  ${BLUE}$BOT_DIR/.env${NC}"
echo -e "  Логи:          ${BLUE}$BOT_DIR/trading_bot.log${NC}"
echo -e "  Бэкапы:        ${BLUE}$USER_HOME/backups/${NC}"
echo

log_warning "Не забудьте настроить .env файл с вашими токенами и API ключами!"
log_info "Автоматический мониторинг и бэкапы уже настроены в cron"

echo
echo "============================================================================"
log_success "Готово! Удачной торговли! 🚀📈"
echo "============================================================================"







