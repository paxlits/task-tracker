# Task Tracker API

API для командного трекера задач. Создавай проекты, ставь задачи, назначай исполнителей, комментируй.

## Стек

- Python 3.11, Django 4.2, Django REST Framework
- PostgreSQL, Redis
- Celery
- Docker, docker-compose
- JWT (simplejwt)
- Swagger (drf-spectacular)
- Pytest, GitHub Actions

## Запуск

```bash
git clone https://github.com/paxlits/task-tracker.git
cd task-tracker
cp .env.example .env
docker compose up -d --build