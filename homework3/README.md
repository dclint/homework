# Homework 3 — Docker Swarm (DinD) + Web‑сервис

Короткий отчёт по шагам и командам. Выполнено на macOS через Docker Desktop, кластер — Docker‑in‑Docker (DinD).

## Что сделано (по ТЗ)
1. Собран образ простого Flask‑сервиса (отдаёт имя и версию).
2. Развёрнут кластер Docker Swarm: 1 manager + 2 worker (DinD).
3. Сервис развёрнут через ingress. На manager задачи не размещаются (manager в drain). Масштабирование: 5 → 6 реплик.
4. Установлена квота по памяти для сервиса.
5. Выполнен rolling update до v2.0.1 с параметрами: delay 10s, parallelism 2.
6. Выполнен откат (rollback) — сервис вернулся на v1.0.0.

Примечание по доступу: из‑за особенностей Desktop‑сетей на macOS добавлен постоянный sidecar‑прокси на порту 18081, который прокидывает на ingress менеджера (8081). Доступ: http://localhost:18081

## Быстрый старт
1) Сеть и узлы DinD:
```bash
docker network create --driver bridge --subnet 10.10.0.0/16 dind-net

docker run -d --privileged --name dind-manager --hostname manager \
  --network dind-net --ip 10.10.0.2 -p 8080:8080 -p 8081:8081 \
  -e DOCKER_TLS_CERTDIR= -v dind-manager-data:/var/lib/docker \
  docker:26-dind --host=tcp://0.0.0.0:8080 --host=unix:///var/run/docker.sock

docker run -d --privileged --name dind-worker1 --hostname worker1 \
  --network dind-net --ip 10.10.0.3 -e DOCKER_TLS_CERTDIR= \
  -v dind-worker1-data:/var/lib/docker docker:26-dind \
  --host=tcp://0.0.0.0:8080 --host=unix:///var/run/docker.sock

docker run -d --privileged --name dind-worker2 --hostname worker2 \
  --network dind-net --ip 10.10.0.4 -e DOCKER_TLS_CERTDIR= \
  -v dind-worker2-data:/var/lib/docker docker:26-dind \
  --host=tcp://0.0.0.0:8080 --host=unix:///var/run/docker.sock
```

2) Контекст, init и join:
```bash
docker context create dind-manager --docker "host=tcp://127.0.0.1:8080"
docker --context dind-manager swarm init --advertise-addr 10.10.0.2
WORKER_TOKEN=$(docker --context dind-manager swarm join-token worker -q)
docker exec dind-worker1 docker swarm join --token "$WORKER_TOKEN" 10.10.0.2:2377
docker exec dind-worker2 docker swarm join --token "$WORKER_TOKEN" 10.10.0.2:2377
docker --context dind-manager node update --availability drain manager
```

3) Образ и сервис:
```bash
docker build -t homework3-web:1.0.0 /Users/macbook/Desktop/homework/homework3
docker save homework3-web:1.0.0 | docker --context dind-manager load
docker save homework3-web:1.0.0 | docker exec -i dind-worker1 docker load
docker save homework3-web:1.0.0 | docker exec -i dind-worker2 docker load

docker --context dind-manager service create \
  --name homework3-web --replicas 2 \
  --publish published=8081,target=5000 \
  homework3-web:1.0.0
```

4) Прокси для доступа с хоста и проверка:
```bash
docker run -d --name sidecar-18081 --restart unless-stopped \
  --network dind-net -p 18081:18081 \
  alpine/socat -d -d TCP-LISTEN:18081,fork,reuseaddr TCP:10.10.0.2:8081
open http://localhost:18081
curl http://localhost:18081/health
```

5) Масштабирование и лимит памяти:
```bash
docker --context dind-manager service scale homework3-web=5
docker --context dind-manager service scale homework3-web=6
docker --context dind-manager service update --limit-memory 128m homework3-web
```

6) Rolling update и откат:
```bash
docker build -t homework3-web:2.0.1 /Users/macbook/Desktop/homework/homework3
docker save homework3-web:2.0.1 | docker --context dind-manager load
docker save homework3-web:2.0.1 | docker exec -i dind-worker2 docker load

docker --context dind-manager service update \
  --image homework3-web:2.0.1 \
  --update-parallelism 2 --update-delay 10s \
  homework3-web

curl http://localhost:18081/health   # ожидаем version: 2.0.1

docker --context dind-manager service rollback homework3-web
curl http://localhost:18081/health   # ожидаем version: 1.0.0
```

## Структура
```
homework3/
├── app.py              # Flask‑приложение (порт 5000)
├── requirements.txt    # Зависимости
├── Dockerfile          # Сборка образа
└── README.md           # Этот файл
```

## Замечания
- Публикация портов для DinD на менеджере делается при создании контейнера (`-p 8080:8080 -p 8081:8081`).
- Внешний вход — через менеджер; ingress распределяет трафик по воркерам.
- На macOS прямой доступ на `localhost:8081` может не работать из‑за Desktop‑маршрутизации, поэтому добавлен стабильный прокси `sidecar-18081` на 18081.

## Версии
- v1.0.0 — базовая версия сервиса (итоговое состояние после rollback по ТЗ)
- v2.0.1 — использована для демонстрации rolling update (далее откат на v1.0.0)
