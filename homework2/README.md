# Задание 2: Многоконтейнерное веб-приложение

Веб-приложение состоит из нескольких сервисов:
- **Nginx** - reverse proxy для маршрутизации запросов
- **Web App** - Flask приложение с главной страницей (Hello World)
- **Admin Panel** - phpMyAdmin для управления базой данных
- **MySQL** - база данных для админ-панели

## Файлы
- `docker-compose.yaml` - конфигурация многоконтейнерного приложения
- `nginx.conf` - конфигурация Nginx
- `Dockerfile` - Dockerfile для Flask приложения
- `web_app/` - Flask приложение
  - `app.py` - основное приложение
  - `requirements.txt` - Python зависимости

## Запуск приложения

### С помощью Docker Compose (рекомендуется)
```bash
# Запуск всех сервисов
docker-compose up -d

# Просмотр логов
docker-compose logs -f

# Остановка сервисов
docker-compose down
```

### Доступ к приложению
- **Главная страница**: http://localhost/ - Hello World
- **Админ-панель**: http://localhost/admin - phpMyAdmin

### Данные для входа в админ-панель
- **Сервер**: admin-db
- **Пользователь**: admin
- **Пароль**: admin123

## Локальный запуск (для разработки)

### Flask приложение
```bash
cd web_app
pip install -r requirements.txt
python app.py
```
