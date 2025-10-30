# Домашние задания

Этот репозиторий содержит задания по контейнеризации приложений с помощью Docker и оркестрации с помощью Ansible.

## 📁 Структура проекта

```
homework/
├── homework1/           # Задание 1: Hello World в Docker
│   ├── hello.py        # Python скрипт
│   ├── Dockerfile      # Docker конфигурация
│   └── README.md       # Инструкции для задания 1
├── homework2/           # Задание 2: Многоконтейнерное веб-приложение
│   ├── docker-compose.yaml  # Конфигурация сервисов
│   ├── nginx.conf       # Конфигурация Nginx
│   ├── Dockerfile       # Dockerfile для Flask
│   ├── web_app/         # Flask приложение
│   │   ├── app.py      # Основное приложение
│   │   └── requirements.txt
│   └── README.md        # Инструкции для задания 2
├── homework3/           # Задание 3: Docker Swarm кластер + веб-сервис (DinD)
│   ├── app.py           # Flask-приложение
│   ├── Dockerfile       # Dockerfile сервиса
│   ├── requirements.txt # Зависимости
│   └── README.md        # Инструкции для задания 3 (Swarm)
├── homework4/           # Задание 4: Оркестрация узлов в Ansible
│   ├── ansible/         # Ansible конфигурация
│   │   ├── playbook.yml # Плейбук для установки Docker
│   │   ├── inventory.ini # Инвентарь с узлами
│   │   └── roles/       # Роли Ansible
│   └── README.md        # Инструкции для задания 4
├── homework5/           # Задание 5: Конфигурация на основе вытягивания (Ansible Pull)
│   ├── local.yml        # Локальный плейбук для ansible-pull
│   └── README.md        # Инструкции для задания 5
└── README.md            # Этот файл
```

## 🚀 Задания

### Задание 1: Hello World в Docker
**Папка**: `homework1/`
- Простое Python приложение "Hello World"
- Контейнеризация с помощью Dockerfile
- Базовые принципы работы с Docker

### Задание 2: Многоконтейнерное веб-приложение
**Папка**: `homework2/`
- Flask приложение с Hello World на главной странице
- Админ-панель (phpMyAdmin) по адресу `/admin`
- Nginx для маршрутизации запросов
- MySQL база данных
- Docker Compose для оркестрации сервисов

### Задание 3: Docker Swarm кластер + веб-сервис (DinD)
**Папка**: `homework3/`
- Flask веб-сервис (отдаёт имя и версию)
- Кластер Docker Swarm: 1 manager (drain) + 2 workers (DinD)
- Сервис через ingress, масштабирование 5→6, лимит памяти
- Rolling update до v2.0.1 (delay 10s, parallelism 2), затем rollback
- Доступ на macOS через постоянный прокси: http://localhost:18081

### Задание 4: Оркестрация узлов в Ansible
**Папка**: `homework4/`
- Создание двух виртуальных машин (A и B)
- Настройка SSH-доступа с машины A на машину B
- Установка Ansible на машине A
- Создание роли `docker_setup` для установки Docker
- Создание плейбука для применения роли на узле B
- Установка и настройка Docker на целевой машине через Ansible

### Задание 5: Конфигурация на основе вытягивания (Ansible Pull)
**Папка**: `homework5/`
- Развертывание конфигурации из внешнего git репозитория
- Использование `ansible-pull` для автоматического вытягивания и применения конфигурации
- Локальный плейбук `local.yml` в git репозитории
- Автоматическое развертывание приложения и настройка веб-сервера на целевой машине

## 📖 Инструкции по запуску

Для каждого задания перейдите в соответствующую папку и следуйте инструкциям в README.md файле:

```bash
# Задание 1
cd homework1
# Следуйте инструкциям в homework1/README.md

# Задание 2
cd homework2
# Следуйте инструкциям в homework2/README.md

# Задание 3
cd homework3
# Следуйте инструкциям в homework3/README.md

# Задание 4
cd homework4
# Следуйте инструкциям в homework4/README.md

# Задание 5
cd homework5
# Следуйте инструкциям в homework5/README.md
```
