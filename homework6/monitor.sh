#!/bin/bash
# Скрипт для мониторинга выполнения Ansible playbook

VM_NAME="ans-a"
LOG_FILE="/tmp/final_run.log"

echo "╔═══════════════════════════════════════════════════════════╗"
echo "║    Мониторинг выполнения Ansible Playbook                 ║"
echo "╚═══════════════════════════════════════════════════════════╝"
echo ""

# Проверка, запущен ли playbook
if multipass exec $VM_NAME -- ps aux | grep -q '[a]nsible-playbook'; then
    echo "✓ Playbook ВЫПОЛНЯЕТСЯ"
    echo ""
    echo "📊 Последние 20 строк лога:"
    echo "─────────────────────────────────────────────────────────"
    multipass exec $VM_NAME -- tail -20 $LOG_FILE 2>/dev/null | tail -20 || multipass exec $VM_NAME -- tail -20 /tmp/playbook_progress.log 2>/dev/null | tail -20
    echo ""
    echo "📈 Статистика выполнения:"
    echo "─────────────────────────────────────────────────────────"
    multipass exec $VM_NAME -- bash -c "tail -100 $LOG_FILE 2>/dev/null | grep 'PLAY RECAP' -A 5 || tail -100 /tmp/playbook_progress.log 2>/dev/null | grep 'PLAY RECAP' -A 5" || echo "Статистика пока недоступна"
    echo ""
    echo "🔍 Текущий этап:"
    echo "─────────────────────────────────────────────────────────"
    multipass exec $VM_NAME -- bash -c "tail -5 $LOG_FILE 2>/dev/null | grep -E '(PLAY|TASK)' | tail -3 || tail -5 /tmp/playbook_progress.log 2>/dev/null | grep -E '(PLAY|TASK)' | tail -3" || echo "Определение этапа..."
else
    echo "✓ Playbook ЗАВЕРШЕН или НЕ ЗАПУЩЕН"
    echo ""
    echo "📋 Финальная статистика:"
    echo "─────────────────────────────────────────────────────────"
    multipass exec $VM_NAME -- bash -c "tail -30 $LOG_FILE 2>/dev/null | grep -A 10 'PLAY RECAP' || tail -30 /tmp/playbook_progress.log 2>/dev/null | grep -A 10 'PLAY RECAP'" || echo "Лог недоступен"
fi

echo ""
echo "💡 Для обновления выполните: bash monitor.sh"
echo ""

