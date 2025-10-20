# Задание 1: Hello World в Docker

Простое Python приложение "Hello World" с Docker контейнеризацией.

## Файлы
- `hello.py` - Python скрипт, выводящий "Hello, world!"
- `Dockerfile` - конфигурация для сборки Docker образа
- `README.md` - инструкции по запуску

## Запуск

### Локально
```bash
python hello.py
```

### В Docker
```bash
# Сборка образа
docker build -t hello-world-python .

# Запуск контейнера
docker run --rm hello-world-python
```

### Сборка для разных платформ
```bash
docker buildx create --name hw-builder --use || docker buildx use hw-builder
docker buildx build --platform linux/amd64 -t helloworld:local --load .
docker run --rm helloworld:local
```
