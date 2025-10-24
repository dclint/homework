# Homework 3 — Docker Swarm (DinD) + Web-сервис

Короткий отчёт по шагам и командам. Всё выполнено на macOS через Docker Desktop, кластер — Docker-in-Docker (DinD).

## Что сделано (по ТЗ)
1. Собран образ простого Flask‑сервиса (отдаёт имя и версию).
2. Развёрнут кластер Docker Swarm: 1 manager + 2 worker (DinD).
3. Сервис развёрнут через ingress. На manager задачи не размещаются (manager в drain). Масштабирование: 5 реплик → 6 реплик.
4. Для сервиса установлена квота по памяти.
5. Выполнен rolling update до v2.0.1 с параметрами: delay 10s, parallelism 2.
6. Выполнен откат (rollback) — сервис вернулся на v1.0.0.

Дополнительно (после выполнения п.1–10 ТЗ):
- Добавлена поддержка переменной окружения APP_VERSION в приложении и выполнено обновление до v2.0.2 (это отдельный шаг после успешного отката, не «версия после отката»).

Примечание по доступу: из-за особенностей Desktop-сетей на macOS создал постоянный sidecar-прокси на порту 18081, который прокидывает на ingress менеджера (8081). Доступ к сервису: http://localhost:18081

## Структура
```
homework3/
├── app.py              # Flask-приложение (порт 5000)
├── requirements.txt    # Зависимости
├── Dockerfile          # Сборка образа
└── README.md           # Этот файл
```

## Кластер Swarm (DinD) — ключевые команды
Сеть для DinD:
```bash
docker network create --driver bridge --subnet 10.10.0.0/16 dind-net
```

Менеджер с нужными портами сразу (важно!):
```bash
docker run -d --privileged \
  --name dind-manager --hostname manager \
  --network dind-net --ip 10.10.0.2 \
  -p 8080:8080 -p 8081:8081 \
  -e DOCKER_TLS_CERTDIR= \
  -v dind-manager-data:/var/lib/docker \
  docker:26-dind \
  --host=tcp://0.0.0.0:8080 --host=unix:///var/run/docker.sock
```

Два воркера без публикации портов:
```bash
docker run -d --privileged --name dind-worker1 --hostname worker1 \
  --network dind-net --ip 10.10.0.3 \
  -e DOCKER_TLS_CERTDIR= -v dind-worker1-data:/var/lib/docker \
  docker:26-dind --host=tcp://0.0.0.0:8080 --host=unix:///var/run/docker.sock

docker run -d --privileged --name dind-worker2 --hostname worker2 \
  --network dind-net --ip 10.10.0.4 \
  -e DOCKER_TLS_CERTDIR= -v dind-worker2-data:/var/lib/docker \
  docker:26-dind --host=tcp://0.0.0.0:8080 --host=unix:///var/run/docker.sock
```

Контекст менеджера и инициализация Swarm:
```bash
docker context create dind-manager --docker "host=tcp://127.0.0.1:8080"
docker --context dind-manager swarm init --advertise-addr 10.10.0.2
WORKER_TOKEN=$(docker --context dind-manager swarm join-token worker -q)
docker exec dind-worker1 docker swarm join --token "$WORKER_TOKEN" 10.10.0.2:2377
docker exec dind-worker2 docker swarm join --token "$WORKER_TOKEN" 10.10.0.2:2377
docker --context dind-manager node update --availability drain manager
```

## Образ и сервис
Сборка базовой версии и загрузка на узлы:
```bash
docker build -t homework3-web:1.0.0 /Users/macbook/Desktop/homework/homework3
docker save homework3-web:1.0.0 | docker --context dind-manager load
docker save homework3-web:1.0.0 | docker exec -i dind-worker1 docker load
docker save homework3-web:1.0.0 | docker exec -i dind-worker2 docker load
```

Сервис с ingress (публикация 8081:5000 через менеджер):
```bash
docker --context dind-manager service create \
  --name homework3-web \
  --replicas 2 \
  --publish published=8081,target=5000 \
  homework3-web:1.0.0
```

Постоянный прокси на хосте (18081 → 10.10.0.2:8081):
```bash
docker run -d --name sidecar-18081 --restart unless-stopped \
  --network dind-net -p 18081:18081 \
  alpine/socat -d -d TCP-LISTEN:18081,fork,reuseaddr TCP:10.10.0.2:8081
```

Проверка в браузере/CLI:
```bash
open http://localhost:18081
curl http://localhost:18081/health
```

### Параметры окружения
Приложение читает версию из переменной окружения `APP_VERSION` (если переменная не задана — используется дефолт из кода).

Пример локального запуска контейнера с версией из env:
```bash
docker run --rm -e APP_VERSION=3.0.0 -p 8080:5000 homework3-web:2.0.2
curl http://localhost:8080/health
```

## Масштабирование и лимиты
До 5 реплик, затем до 6 (на менеджере задач нет — drain):
```bash
docker --context dind-manager service scale homework3-web=5
docker --context dind-manager service scale homework3-web=6
```

Лимит памяти (пример: 128 MiB):
```bash
docker --context dind-manager service update --limit-memory 128m homework3-web
```

## Rolling update и откат
Обновление версии приложения:
1) Поднять версию в `app.py` (например, 2.0.1), собрать/загрузить образ:
```bash
docker build -t homework3-web:2.0.1 /Users/macbook/Desktop/homework/homework3
docker save homework3-web:2.0.1 | docker --context dind-manager load
docker save homework3-web:2.0.1 | docker exec -i dind-worker2 docker load
# (если worker1 недоступен — обновление пройдёт по доступным узлам)
```

2) Rolling update (delay 10s, parallelism 2):
```bash
docker --context dind-manager service update \
  --image homework3-web:2.0.1 \
  --env-add APP_VERSION=2.0.1 \
  --update-parallelism 2 \
  --update-delay 10s \
  homework3-web
```

Проверка версии:
```bash
curl http://localhost:18081/health  # version: 2.0.1
```

Откат:
```bash
docker --context dind-manager service rollback homework3-web
curl http://localhost:18081/health  # version: 1.0.0
```

### Дополнительно: версия из окружения и v2.0.2 (после выполнения ТЗ)
После выполнения пунктов ТЗ и отката до v1.0.0, добавлена поддержка версии из переменной окружения и выполнено обновление до v2.0.2.

Сборка и загрузка образа:
```bash
docker build -t homework3-web:2.0.2 /Users/macbook/Desktop/homework/homework3
docker save homework3-web:2.0.2 | docker --context dind-manager load
docker save homework3-web:2.0.2 | docker exec -i dind-worker2 docker load
```

Обновление сервиса c передачей переменной окружения:
```bash
docker --context dind-manager service update \
  --image homework3-web:2.0.2 \
  --env-add APP_VERSION=2.0.2 \
  --update-parallelism 2 \
  --update-delay 5s \
  homework3-web
```

Проверка:
```bash
curl http://localhost:18081/health  # version: 2.0.2
```

## Замечания
- Публикация портов для DinD на менеджере делается при создании контейнера (`-p 8080:8080 -p 8081:8081`).
- Внешний вход — через менеджер; ingress распределяет трафик по воркерам.
- На macOS прямой доступ на `localhost:8081` может не работать из-за Desktop-маршрутизации, поэтому добавлен стабильный прокси `sidecar-18081` на 18081.

## Версии
- v1.0.0 — базовая версия сервиса (итоговое состояние после rollback по ТЗ)
- v2.0.1 — использована для демонстрации rolling update (далее откат на v1.0.0)
- v2.0.2 — дополнительное улучшение (после выполнения ТЗ): чтение версии из APP_VERSION и обновление сервиса
