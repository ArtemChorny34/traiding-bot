#!/bin/bash

# ============================================================================
# Быстрое развертывание Trading Bot на новом VPS сервере
# ============================================================================

set -e

# Цвета
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

# Проверка аргументов
if [[ $# -lt 1 ]]; then
    echo "Использование: $0 <server_ip> [ssh_port]"
    echo "Пример: $0 192.168.1.100"
    echo "Пример: $0 192.168.1.100 2222"
    exit 1
fi

SERVER_IP="$1"
SSH_PORT="${2:-22}"

echo "============================================================================"
echo -e "${GREEN}     Быстрое развертывание Trading Bot на VPS${NC}"
echo "============================================================================"
echo
echo -e "Сервер: ${BLUE}$SERVER_IP:$SSH_PORT${NC}"
echo

# Функция для выполнения команд на удаленном сервере
run_remote() {
    ssh -p "$SSH_PORT" "root@$SERVER_IP" "$1"
}

# Функция для копирования файлов
copy_files() {
    scp -P "$SSH_PORT" "$1" "root@$SERVER_IP:$2"
}

# Проверка подключения
log_info "Проверка подключения к серверу..."
if ! ping -c 1 "$SERVER_IP" > /dev/null 2>&1; then
    log_error "Сервер $SERVER_IP недоступен"
    exit 1
fi

if ! nc -z "$SERVER_IP" "$SSH_PORT" 2>/dev/null; then
    log_error "SSH порт $SSH_PORT недоступен на сервере $SERVER_IP"
    exit 1
fi

log_success "Подключение к серверу доступно"

# Первоначальная настройка сервера
log_info "Выполняем первоначальную настройку сервера..."

run_remote "
# Обновление системы
export DEBIAN_FRONTEND=noninteractive
apt update && apt upgrade -y

# Установка базовых пакетов
apt install -y curl wget git nano htop python3 python3-pip python3-venv

# Создание пользователя tradingbot
if ! id tradingbot > /dev/null 2>&1; then
    useradd -m -s /bin/bash tradingbot
    usermod -aG sudo tradingbot
    echo 'tradingbot ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers.d/tradingbot
fi

# Создание SSH директории для tradingbot
mkdir -p /home/tradingbot/.ssh
cp /root/.ssh/authorized_keys /home/tradingbot/.ssh/ 2>/dev/null || true
chown -R tradingbot:tradingbot /home/tradingbot/.ssh
chmod 700 /home/tradingbot/.ssh
chmod 600 /home/tradingbot/.ssh/authorized_keys 2>/dev/null || true
"

log_success "Пользователь tradingbot создан"

# Копирование файлов бота
log_info "Копирование файлов Trading Bot на сервер..."

# Создаем временную директорию для файлов
TEMP_DIR=$(mktemp -d)
cp *.py "$TEMP_DIR/" 2>/dev/null || true
cp *.txt "$TEMP_DIR/" 2>/dev/null || true
cp *.md "$TEMP_DIR/" 2>/dev/null || true
cp .env "$TEMP_DIR/" 2>/dev/null || cp env_example.txt "$TEMP_DIR/.env" 2>/dev/null || true

# Создаем архив
tar -czf "$TEMP_DIR/trading-bot.tar.gz" -C . \
    --exclude='venv' \
    --exclude='__pycache__' \
    --exclude='*.pyc' \
    --exclude='.git' \
    .

# Копируем архив на сервер
scp -P "$SSH_PORT" "$TEMP_DIR/trading-bot.tar.gz" "root@$SERVER_IP:/tmp/"

# Извлекаем на сервере
run_remote "
cd /home/tradingbot
mkdir -p trading-bot
cd trading-bot
tar -xzf /tmp/trading-bot.tar.gz
chown -R tradingbot:tradingbot /home/tradingbot
rm /tmp/trading-bot.tar.gz
"

# Очистка временной директории
rm -rf "$TEMP_DIR"

log_success "Файлы скопированы на сервер"

# Копирование и запуск скрипта установки
log_info "Запуск автоматической установки на сервере..."

# Копируем скрипт установки
scp -P "$SSH_PORT" "install_vps.sh" "tradingbot@$SERVER_IP:/home/tradingbot/"

# Запускаем установку от имени пользователя tradingbot
ssh -p "$SSH_PORT" "tradingbot@$SERVER_IP" "chmod +x /home/tradingbot/install_vps.sh && /home/tradingbot/install_vps.sh"

log_success "Автоматическая установка завершена"

# Настройка файрвола
log_info "Настройка базовой безопасности..."

run_remote "
# Установка ufw
apt install -y ufw

# Настройка файрвола
ufw --force enable
ufw default deny incoming
ufw default allow outgoing
ufw allow $SSH_PORT/tcp
ufw allow 80/tcp
ufw allow 443/tcp

# Установка fail2ban
apt install -y fail2ban
systemctl enable fail2ban
systemctl start fail2ban
"

log_success "Базовая безопасность настроена"

# Финальная проверка
log_info "Выполняем финальную проверку..."

FINAL_STATUS=$(ssh -p "$SSH_PORT" "tradingbot@$SERVER_IP" "
sudo systemctl start trading-bot 2>/dev/null || true
sleep 3
sudo systemctl is-active trading-bot 2>/dev/null || echo 'inactive'
")

if [[ "$FINAL_STATUS" == "active" ]]; then
    log_success "Trading Bot успешно запущен!"
else
    log_warning "Trading Bot не запущен (возможно, нужно настроить .env файл)"
fi

echo
echo "============================================================================"
log_success "Развертывание завершено!"
echo "============================================================================"
echo

echo -e "${YELLOW}Подключение к серверу:${NC}"
echo -e "  ${BLUE}ssh -p $SSH_PORT tradingbot@$SERVER_IP${NC}"
echo

echo -e "${YELLOW}Следующие шаги:${NC}"
echo "1. Подключитесь к серверу:"
echo -e "   ${BLUE}ssh -p $SSH_PORT tradingbot@$SERVER_IP${NC}"
echo
echo "2. Отредактируйте конфигурацию:"
echo -e "   ${BLUE}./edit_config.sh${NC}"
echo
echo "3. Перезапустите бота:"
echo -e "   ${BLUE}./bot_control.sh restart${NC}"
echo
echo "4. Проверьте статус:"
echo -e "   ${BLUE}./bot_control.sh status${NC}"
echo

echo -e "${YELLOW}Управление ботом:${NC}"
echo -e "  ${BLUE}./bot_control.sh start${NC}     - запустить"
echo -e "  ${BLUE}./bot_control.sh stop${NC}      - остановить"
echo -e "  ${BLUE}./bot_control.sh restart${NC}   - перезапустить"
echo -e "  ${BLUE}./bot_control.sh logs${NC}      - показать логи"
echo

echo -e "${YELLOW}Важно:${NC}"
echo -e "• Настройте .env файл с вашими токенами и API ключами"
echo -e "• Мониторинг и автобэкапы уже настроены"
echo -e "• Файрвол настроен (разрешены порты: $SSH_PORT, 80, 443)"

echo
log_success "VPS сервер готов к работе! 🚀"




