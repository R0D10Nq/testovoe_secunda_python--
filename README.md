# Тестовое задание: Directory API (FastAPI)

REST API для справочника организаций, зданий и деятельностей. Авторизация по X-API-Key. Поиск, фильтры и простые гео-запросы.

## Стек

- FastAPI, Pydantic v2
- SQLAlchemy 2.x, Alembic
- SQLite по умолчанию или любая БД через `DATABASE_URL`
- Docker

## Конфигурация

Переменные окружения (см. `.env.example`):

- `API_KEY` (default: `secret-key`)
- `DATABASE_URL` (default: `sqlite:///./app.db`)
- `SEED_ON_STARTUP` (default: `false`)

## Локальный запуск

```bash
# 1) Настроить окружение
python -m venv .venv && . .venv/bin/activate  # Windows: .venv\\Scripts\\activate
pip install -r requirements.txt

# 2) (опционально) Скопировать .env и при необходимости поправить значения
cp .env.example .env  # Windows: copy .env.example .env

# 3) Миграции и (опционально) сидинг
alembic upgrade head
python -m app.seed  # заполнит БД тестовыми данными

# 4) Запустить API
uvicorn app.main:app --reload
```

Заголовок: `X-API-Key: <твой ключ>` (по умолчанию `secret-key`)

Документация OpenAPI: <http://127.0.0.1:8000/docs> (или /redoc)

## Docker

```bash
docker build -t directory-api .
# опционально засеять базу при старте
docker run -e API_KEY=secret-key -e SEED_ON_STARTUP=true -p 8000:8000 directory-api
```

## Эндпоинты

- GET `/buildings/` - список зданий
- GET `/organizations/` - список организаций, фильтры:
  - `building_id`
  - `activity_id`
  - `activity_name` (точное совпадение без учета регистра)
  - `include_descendants` (bool)
  - `name` (подстрока без учета регистра)
- GET `/organizations/{id}` - организация по id (со зданием, телефонами, видами деятельности)
- GET `/organizations/search?query=...` - поиск по названию организации
- GET `/organizations/nearby?lat=&lon=&radius_km=` - организации в радиусе
- GET `/organizations/within-rectangle?min_lat=&max_lat=&min_lon=&max_lon=` - организации внутри прямоугольника

Во всех запросах указывай заголовок `X-API-Key`

