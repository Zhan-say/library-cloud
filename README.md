# Library Cloud - каталог библиотеки

Учебный облачный проект по дисциплине **«Основы облачных технологий»**.
Это небольшое веб-приложение (API) для электронного каталога городской библиотеки: можно посмотреть список книг, найти книгу по названию или автору и узнать, есть ли она в наличии.

Вариант 6 - информационная система организации (библиотека).

## Архитектура

| Компонент | Назначение | Связь с другими |
|---|---|---|
| Клиент (браузер / сайт библиотеки) | Отправляет запросы к API | Обращается к веб-приложению по HTTP |
| Веб-приложение (Flask) | Обрабатывает запросы: список книг, поиск, проверка работы | Читает данные о книгах |
| Данные каталога | Список книг (пока хранится в коде, потом в облачном хранилище) | Используются приложением |
| Конфигурация | Порт и версия приложения через переменные окружения | Читается приложением при запуске |

Пользователи системы: читатели (ищут книги) и библиотекари (смотрят наличие). Схема есть в [docs/architecture.md](docs/architecture.md).

## Структура репозитория

- `app.py` - исходный код приложения
- `requirements.txt` - зависимости Python
- `docs/` - документация проекта
- `.gitignore` - файлы, которые не попадают в git

## API

| Маршрут | Что возвращает |
|---|---|
| `GET /` | название сервиса и версию |
| `GET /health` | `{"status": "ok"}` - проверка работы |
| `GET /books?q=текст` | список книг, можно искать по названию или автору |
| `GET /books/<id>` | одна книга или ошибка 404 |

## Запуск

1. Клонировать репозиторий:
```bash
git clone https://github.com/Zhan-say/library-cloud.git
cd library-cloud
```
2. Создать виртуальное окружение и установить зависимости:
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```
3. Запустить приложение:
```bash
python app.py
```
4. Открыть в браузере http://127.0.0.1:8000/books

## Технологии

- Python 3.12, Flask
- Git и [GitHub](https://github.com)

## Автор

Дюсембек Жансая, группа ИСР262ДК

## Развертывание на виртуальной машине

ВМ: Ubuntu Server 22.04 (VirtualBox), 2 CPU, 2 ГБ RAM, 20 ГБ диск, сеть NAT с пробросом порта 8080 -> 8000.

```bash
sudo apt update
sudo apt install -y git python3-venv python3-pip
git clone https://github.com/Zhan-say/library-cloud.git
cd library-cloud
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export APP_VERSION=1.0.0
python app.py
```

Проверка на самой ВМ (во втором терминале):

```bash
curl http://127.0.0.1:8000/health
ss -ltnp | grep 8000
```

С хост-компьютера: http://127.0.0.1:8080/books (через проброс порта VirtualBox).

## Автоматические проверки

[![CI](https://github.com/Zhan-say/library-cloud/actions/workflows/ci.yml/badge.svg)](https://github.com/Zhan-say/library-cloud/actions/workflows/ci.yml)

При каждом **push** и **pull request** GitHub Actions запускает workflow [ci.yml](.github/workflows/ci.yml):

1. устанавливает зависимости из `requirements-dev.txt`;
2. проверяет код линтером **flake8**;
3. запускает тесты **pytest** (папка `tests/`).

Проверка идёт на двух версиях Python - 3.11 и 3.12 (strategy.matrix).

Локальная проверка:

```bash
pip install -r requirements-dev.txt
flake8 .
python -m pytest -v
```

## Облачное хранилище и конфигурация

Файл каталога `data/books.csv` загружается в S3-совместимое объектное хранилище (bucket `library-catalog`). Для работы используется библиотека **boto3**.

- `config.py` - читает настройки из переменных окружения и проверяет, что все обязательные заданы
- `storage.py` - загрузка файла (с метаданными), список объектов по префиксу, скачивание и удаление
- `.env.example` - пример переменных без настоящих значений

Запуск:

```bash
cp .env.example .env      # заполнить своими значениями
set -a; source .env; set +a
python storage.py
```

Файл `.env` добавлен в `.gitignore`, секреты в репозиторий не попадают. В GitHub Actions проверка идёт через workflow [storage-demo.yml](.github/workflows/storage-demo.yml): поднимается временное S3-хранилище (S3Mock), а ключи генерируются случайно при каждом запуске.

## Docker и автоматическая сборка образа

[![Docker Image CI](https://github.com/Zhan-say/library-cloud/actions/workflows/docker-build.yml/badge.svg)](https://github.com/Zhan-say/library-cloud/actions/workflows/docker-build.yml)

Локальный запуск в контейнере:

```bash
docker build -t library-cloud:local .
docker run -d -p 8000:8000 --name library library-cloud:local
curl http://127.0.0.1:8000/health
```

Workflow [docker-build.yml](.github/workflows/docker-build.yml) запускается при push, pull request и вручную (workflow_dispatch):

1. собирает образ через Docker Buildx с тегом `library-cloud:zhansaya-<номер запуска>` (в реестр не публикуется);
2. проверяет, что образ есть на runner (`docker image inspect`);
3. делает smoke-тест: запускает контейнер и проверяет `GET /health`.

Для ускорения используется кэш слоёв BuildKit в GitHub Actions Cache.

**Типовая ошибка:** в Dockerfile указан файл, которого нет в проекте (например `COPY main.py .`). Шаг Build image падает с ошибкой `"/main.py": not found`. Решение - проверить имя файла и .dockerignore.

## Автоматическое развёртывание (CD)

Workflow [deploy.yml](.github/workflows/deploy.yml): при push в main сначала идут тесты, потом файлы передаются на сервер по SSH (scp), приложение запускается через `docker compose up -d --build` и проверяется `GET /health`. Pull request только прогоняет тесты и не разворачивает.

> Ограничение: у меня нет сервера с публичным IP, поэтому в учебном варианте "сервером" выступает сам runner: на нём поднимается SSH-сервер с временным ключом, и деплой идёт на 127.0.0.1. Для настоящей ВМ нужно только поменять DEPLOY_HOST/DEPLOY_USER и перенести ключ в GitHub Secrets.

## Kubernetes

Каталог `k8s/`: `deployment.yaml` (3 реплики, readiness/liveness проверки /health, лимиты ресурсов) и `service.yaml` (ClusterIP, порт 80 -> 8000). Проверка в временном кластере kind - workflow [k8s-ci.yml](.github/workflows/k8s-ci.yml).

## Infrastructure as Code

Каталог `infra/`: Terraform создаёт учебный файл `generated/<env>-deployment.txt` с параметрами project, environment, replicas, owner. State и generated/ в git не попадают. Проверка - [terraform-check.yml](.github/workflows/terraform-check.yml).

```bash
cd infra
terraform init
terraform plan
terraform apply
terraform destroy
```

## Итоговый CI/CD pipeline

[![Final CI/CD](https://github.com/Zhan-say/library-cloud/actions/workflows/final-ci.yml/badge.svg)](https://github.com/Zhan-say/library-cloud/actions/workflows/final-ci.yml)

| Job | Что делает |
|---|---|
| unit-tests | устанавливает зависимости и запускает pytest |
| iac-check | terraform fmt -check, init, validate |
| k8s-smoke | только если предыдущие успешны: сборка образа, kind, развёртывание и проверка /health |

Пример ответа /health: `{"status": "ok"}`

Ограничения: кластер kind создаётся только на время запуска workflow, это проверка, а не постоянное размещение. Данные каталога хранятся в коде.

**Текущая версия: 1.1.0**
