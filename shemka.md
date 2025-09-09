[Client / curl / Swagger]
        |
        v
   FastAPI app
   └─ app/main.py (создаёт FastAPI, подключает роутеры)
        |
        +--> Routers (зависимость require_api_key на весь роутер)
        |    ├─ app/routers/buildings.py
        |    └─ app/routers/organizations.py
        |         |
        |         +--> Services
        |         |     ├─ app/services/encoding.py     (нормализация кириллицы)
        |         |     ├─ app/services/activities.py   (BFS по дереву активностей)
        |         |     └─ app/services/geospatial.py   (bbox + haversine)
        |         |
        |         +--> DB Session
        |               └─ app/db/session.py:get_db() -> SessionLocal -> engine
        |
        +--> Security
        |    └─ app/core/security.py: require_api_key (X-API-Key)
        |
        +--> Config
             └─ app/core/config.py: Settings (DATABASE_URL, API_KEY, …)

SQLAlchemy ORM
└─ app/models/*.py
   ├─ Building (1) ──< Organization (N)
   ├─ Organization ──< OrganizationPhone (N)
   └─ Activity (self-join parent_id)
        ^             ^
        | (M2M)       | (BFS)
        +-------------+
         organization_activities

Сопутствующее:

- app/schemas/*.py — Pydantic-схемы для ответов
- alembic/ — миграции (env.py + versions/*)
- app/seed.py — безопасный сидинг данных
- Dockerfile + docker-entrypoint.sh — миграции → (опц.) сидинг → uvicorn
