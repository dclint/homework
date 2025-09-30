Короткая инструкция по запуску.

Локально
```bash
python hello.py
```

В Docker
```bash
docker run --rm dimabezos/hello-world-python:latest
```

Собрать локальный образ (тест)
```bash
docker buildx create --name hw-builder --use || docker buildx use hw-builder
docker buildx build --platform linux/amd64 -t helloworld:local --load .
docker run --rm helloworld:local
```
