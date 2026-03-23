# Organization Directory API

REST API справочника организаций на **FastAPI + SQLAlchemy + Alembic + PostgreSQL**.

## Стек

| Компонент | Версия |
|-----------|--------|
| Python | 3.12 |
| FastAPI | 0.111 |
| SQLAlchemy | 2.0 |
| Alembic | 1.13 |
| PostgreSQL | 16 |
| Uvicorn | 0.29 |

---

## Структура проекта

```
org_directory/
├── app/
│   ├── main.py          # FastAPI app, подключение роутеров
│   ├── config.py        # Настройки (pydantic-settings)
│   ├── database.py      # Engine, SessionLocal, Base
│   ├── models.py        # SQLAlchemy ORM модели
│   ├── schemas.py       # Pydantic схемы (request/response)
│   ├── deps.py          # Зависимости: DB-сессия, проверка API-ключа
│   └── routers/
│       ├── organizations.py
│       ├── buildings.py
│       └── activities.py
├── alembic/
│   ├── env.py
│   └── versions/
│       └── 001_initial.py
├── seed.py              # Тестовые данные
├── alembic.ini
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

---

## Быстрый старт (Docker)

```bash
# 1. Клонировать проект
cd org_directory

# 2. Создать .env
cp .env.example .env

# 3. Запустить
docker compose up --build
```

После старта контейнер автоматически:
1. Применит миграции (`alembic upgrade head`)
2. Загрузит тестовые данные (`python seed.py`)
3. Запустит сервер на `http://localhost:8000`

---

## Локальный запуск (без Docker)

```bash
# Создать и активировать venv
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

pip install -r requirements.txt

# Настроить .env - указать DATABASE_URL на локальный PostgreSQL
cp .env.example .env

# Применить миграции
alembic upgrade head

# Загрузить тестовые данные
python seed.py

# Запустить сервер
uvicorn app.main:app --reload
```

---

## Аутентификация

Все эндпоинты защищены статическим API-ключом.  
Передавайте заголовок:

```
X-API-Key: secret-api-key
```

---

## API endpoints

### Organizations

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/organizations/building/{building_id}` | Организации в здании |
| `GET` | `/organizations/activity/{activity_id}?recursive=true` | Организации по виду деятельности (с вложенностью) |
| `GET` | `/organizations/nearby?lat=&lon=&radius_km=` | Организации в радиусе (км) |
| `GET` | `/organizations/nearby?lat=&lon=&lat_min=&lat_max=&lon_min=&lon_max=` | Организации в прямоугольной области |
| `GET` | `/organizations/search?q=рога` | Поиск по названию |
| `GET` | `/organizations/{id}` | Карточка организации |
| `POST` | `/organizations/` | Создать организацию |

### Buildings

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/buildings/` | Список зданий |
| `POST` | `/buildings/` | Создать здание |

### Activities

| Метод | Путь | Описание |
|-------|------|----------|
| `GET` | `/activities/` | Дерево деятельностей (root-узлы с children) |
| `POST` | `/activities/` | Создать вид деятельности (макс. 3 уровня) |

---

## Документация

- **Swagger UI** → `http://localhost:8000/docs`
- **ReDoc**       → `http://localhost:8000/redoc`

---

## Примеры запросов

```bash
# Организации в здании №1
curl -H "X-API-Key: secret-api-key" http://localhost:8000/organizations/building/1

# Все организации из категории "Еда" и её подкатегорий
curl -H "X-API-Key: secret-api-key" http://localhost:8000/organizations/activity/1?recursive=true

# Организации в радиусе 5 км от точки
curl -H "X-API-Key: secret-api-key" "http://localhost:8000/organizations/nearby?lat=55.76&lon=37.62&radius_km=5"

# Организации в прямоугольной области
curl -H "X-API-Key: secret-api-key" "http://localhost:8000/organizations/nearby?lat=55.76&lon=37.62&lat_min=55.74&lat_max=55.77&lon_min=37.60&lon_max=37.64"

# Поиск по названию
curl -H "X-API-Key: secret-api-key" --get --data-urlencode "q=рога" "http://localhost:8000/organizations/search"
```
