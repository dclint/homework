# Homework5: Конфигурация на основе вытягивания (Ansible Pull)

## Задание

На целевой виртуальной машине обеспечить развертывание конфигурации из внешнего репозитория с помощью инструмента `ansible-pull`.

## Описание решения

`ansible-pull` — это утилита для выполнения Ansible плейбуков локально на целевой машине, автоматически клонируя конфигурацию из git репозитория. Это удобно для управления конфигурацией множества серверов, которые самостоятельно вытягивают и применяют конфигурацию.

## Структура проекта

```
homework5/
├── README.md           # Этот отчет
├── local.yml          # Локальный плейбук для ansible-pull
└── screenshots/       # Скриншоты выполнения
```

## Выполненные шаги

### 1. Подготовка репозитория

Конфигурация размещена в git репозитории по адресу:
```
gitlab.com:dmitrybezyaev/homework.git
```

Ветка: `main`
Путь к плейбуку: `homework5/local.yml`

### 2. Настройка целевой виртуальной машины

Использована виртуальная машина **ans-b** (192.168.64.3) в качестве целевой.

### 3. Установка Ansible на целевой машине

```bash
sudo apt update
sudo apt install -y ansible git
```

### 4. Выполнение ansible-pull

На целевой машине выполнен `ansible-pull` для вытягивания и применения конфигурации:

```bash
sudo ansible-pull \
  -U https://gitlab.com/dmitrybezyaev/homework.git \
  -d /tmp/ansible-pull \
  -i localhost, \
  --checkout main \
  local.yml
```

## Содержимое YML-файла

### `local.yml`

Полное содержимое плейбука см. в файле `local.yml` в этом репозитории.

Плейбук выполняет следующие задачи:
- Обновление apt кэша
- Установка необходимых пакетов (htop, curl, wget, git, vim, net-tools)
- Создание директории приложения `/opt/myapp`
- Создание конфигурационного файла
- Создание веб-страницы с информацией о развертывании
- Установка и настройка nginx для обслуживания приложения
- Запуск nginx

## Последовательность выполненных команд

```
# 1. Подключение к целевой машине
multipass shell ans-b

# 2. Установка Ansible и Git
sudo apt update
sudo apt install -y ansible git

# 3. Проверка версии Ansible
ansible --version

# 4. Выполнение ansible-pull
sudo ansible-pull \
  -U https://gitlab.com/dmitrybezyaev/homework.git \
  -d /tmp/ansible-pull \
  -i localhost, \
  --checkout main \
  local.yml

# 5. Проверка результата
ls -la /opt/myapp/
cat /opt/myapp/config.conf
systemctl status nginx

# 6. Проверка веб-страницы
curl http://localhost
```

## Результаты выполнения

После выполнения `ansible-pull`:
- ✅ Конфигурация успешно вытянута из git репозитория
- ✅ Все задачи плейбука выполнены
- ✅ Приложение развернуто в `/opt/myapp`
- ✅ Nginx настроен и запущен
- ✅ Веб-страница доступна по адресу машины

## Скриншоты

Скриншоты выполнения команды `ansible-pull` и результатов развертывания находятся в папке `screenshots/`.

