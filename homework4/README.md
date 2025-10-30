# Homework4: Оркестрация узлов в Ansible

## Задание

Оркестрация узлов в Ansible: создание виртуальных машин, настройка SSH-доступа, установка Ansible, создание роли и плейбука для установки Docker на целевую машину.

## Выполненные задачи

### 1. Создание виртуальных машин

Созданы две виртуальные машины через Multipass:
- **ans-a** (машина A): `192.168.64.2` — управляющий узел с Ansible
- **ans-b** (машина B): `192.168.64.3` — целевой узел для установки Docker

### 2. Настройка SSH-доступа

- Сгенерирован SSH ключ на машине A (ed25519)
- Публичный ключ добавлен в `authorized_keys` на машине B
- Проверен SSH доступ без пароля с A на B

### 3. Установка Ansible на машине A

- Установлен Ansible версии 2.16.3
- Создан инвентарь с узлом B
- Настроена конфигурация Ansible

### 4. Создание роли `docker_setup`

Создана роль `ansible/roles/docker_setup/tasks/main.yml`, выполняющая:
- Установку зависимостей (apt-transport-https, ca-certificates, curl, gnupg, lsb-release)
- Настройку GPG ключа Docker
- Добавление официального репозитория Docker
- Установку Docker Engine, CLI, containerd, docker-buildx, docker-compose
- Запуск и включение сервиса Docker
- Добавление пользователя в группу docker

### 5. Создание плейбука

Создан плейбук `ansible/playbook.yml`, применяющий роль `docker_setup` на узле B.

### 6. Запуск плейбука и проверка

Плейбук успешно выполнен:
- Все задачи выполнены: `ok=14 changed=1 failed=0 skipped=1`
- Docker установлен на машине B
- Docker версия: 28.5.1
- Docker Compose версия: v2.40.3
- Тестовый контейнер `hello-world` запущен успешно

## Структура проекта

```
homework4/
├── README.md                    # Этот отчет
├── playbook_run.png            # Скриншот выполнения плейбука
├── ansible_playbook_run.log    # Лог выполнения плейбука
└── ansible/
    ├── ansible.cfg             # Конфигурация Ansible
    ├── inventory.ini           # Инвентарь с узлом B
    ├── playbook.yml            # Плейбук для установки Docker
    └── roles/
        └── docker_setup/
            └── tasks/
                └── main.yml    # Задачи роли docker_setup
```

## Содержимое YML-файлов

### `ansible/playbook.yml`

```yaml
---
- name: Setup Docker on host B
  hosts: b
  become: true
  gather_facts: true
  roles:
    - docker_setup
```

### `ansible/roles/docker_setup/tasks/main.yml`

```yaml
---
# Установка Docker CE на Ubuntu (22.04/24.04)

- name: Ensure APT dependencies for Docker are present
  ansible.builtin.apt:
    name:
      - apt-transport-https
      - ca-certificates
      - curl
      - gnupg
      - lsb-release
    state: present
    update_cache: true

- name: Create keyring directory for Docker
  ansible.builtin.file:
    path: /etc/apt/keyrings
    state: directory
    mode: '0755'

- name: Download Docker GPG key
  ansible.builtin.get_url:
    url: https://download.docker.com/linux/ubuntu/gpg
    dest: /etc/apt/keyrings/docker.asc
    mode: '0644'

- name: Convert Docker GPG key to keyring format
  ansible.builtin.command:
    cmd: gpg --dearmor -o /etc/apt/keyrings/docker.gpg /etc/apt/keyrings/docker.asc
    creates: /etc/apt/keyrings/docker.gpg

- name: Ensure Docker GPG keyring is world-readable
  ansible.builtin.file:
    path: /etc/apt/keyrings/docker.gpg
    mode: '0644'

- name: Determine Ubuntu codename
  ansible.builtin.set_fact:
    ubuntu_codename: "{{ ansible_lsb.codename | default('jammy') }}"

- name: Determine architecture for Docker repo
  ansible.builtin.set_fact:
    docker_arch: "{{ 'arm64' if ansible_architecture == 'aarch64' else (ansible_architecture | default('amd64')) }}"

- name: Add Docker repository
  ansible.builtin.copy:
    dest: /etc/apt/sources.list.d/docker.list
    content: |
      deb [arch={{ docker_arch }} signed-by=/etc/apt/keyrings/docker.gpg] https://download.docker.com/linux/ubuntu {{ ubuntu_codename }} stable
    mode: '0644'

- name: Update apt cache (post repo add)
  ansible.builtin.apt:
    update_cache: true

- name: Check if Docker packages are available
  ansible.builtin.command:
    cmd: apt-cache policy docker-ce | grep -q "Candidate:"
  register: docker_packages_check
  failed_when: false
  changed_when: false

- name: Install Docker Engine and plugins via APT
  ansible.builtin.apt:
    name:
      - docker-ce
      - docker-ce-cli
      - containerd.io
      - docker-buildx-plugin
      - docker-compose-plugin
    state: present
  when: docker_packages_check.rc == 0

- name: Install Docker using official script (fallback)
  ansible.builtin.shell: |
    curl -fsSL https://get.docker.com -o /tmp/get-docker.sh
    sh /tmp/get-docker.sh
    rm -f /tmp/get-docker.sh
  when: docker_packages_check.rc != 0

- name: Ensure Docker service is enabled and running
  ansible.builtin.service:
    name: docker
    enabled: true
    state: started

- name: Add SSH user to docker group for rootless usage
  ansible.builtin.user:
    name: "{{ ansible_user | default('ubuntu') }}"
    groups: docker
    append: true
  when: ansible_user is defined
```

## Результаты выполнения плейбука

```
PLAY RECAP *********************************************************************
ans-b                      : ok=14   changed=1    unreachable=0    failed=0    skipped=1
```

## Скриншот выполнения

Скриншот выполнения плейбука сохранен в файле `playbook_run.png`.
