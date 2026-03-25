# Ninja DI

Додаток для створення та керування нотатками з підтримкою зображень та автоматичною генерацією превью.

## Функціональність

- Створення та редагування нотаток
- Завантаження зображень до нотаток
- Автоматична генерація превью зображень (small, medium, big) у фоновому режимі
- JWT-автентифікація користувачів
- REST API на основі Django Ninja

## Технології

- **Backend**: Django + Django Ninja
- **База даних**: PostgreSQL
- **Брокер задач**: Redis
- **Фонові задачі**: Celery
- **Моніторинг Celery**: Flower
- **Docker**: Docker Compose для оркестрації сервісів

## Швидкий старт

### 1. Клонування репозиторію

```bash
git clone <repository-url>
cd ninja_di
```

### 2. Налаштування змінних середовища

Скопіюй файл `.env.example` у `.env` та налаштуй його під себе:

```bash
cp .env.example .env
```

Відредагуй `.env` файл, встановивши актуальні значення для:
- `SECRET_KEY` — секретний ключ Django
- `POSTGRES_PASSWORD` — пароль для PostgreSQL
- `EMAIL_HOST_USER` та `EMAIL_HOST_PASSWORD` — налаштування SMTP для відправки email
- Інші змінні за потреби

### 3. Запуск через Docker Compose

```bash
docker-compose up -d
```

Це запустить наступні сервіси:
- **PostgreSQL** (порт 5432) — база даних
- **Redis** (порт 6379) — брокер повідомлень для Celery
- **Flower** (порт 5555) — веб-інтерфейс для моніторингу Celery
- **Celery Worker 1** та **Celery Worker 2** — обробники фонових задач

### 4. Міграції

Після запуску контейнерів виконай міграції:

```bash
docker-compose exec api python manage.py migrate
```

### 5. Доступ до застосунку

- **API**: http://localhost:8000
- **Flower (моніторинг Celery)**: http://localhost:5555

## Структура проекту

```
ninja_di/
├── core/               # Налаштування Django
├── notes/              # Додаток нотаток
│   ├── models.py       # Моделі (Note, thumbnails)
│   ├── tasks.py        # Celery задачі (генерація превью)
│   ├── services.py     # Бізнес-логіка
│   └── api/            # API ендпоінти
├── users/              # Додаток користувачів
├── docker-compose.yml  # Docker Compose конфігурація
├── .env.example        # Приклад змінних середовища
└── Dockerfile          # Docker образ
```

## API Ендпоінти

- `POST /api/auth/register` — реєстрація користувача
- `POST /api/auth/login` — вхід (отримання JWT токену)
- `GET /api/notes` — список нотаток
- `POST /api/notes` — створення нотатки
- `GET /api/notes/{id}` — отримання нотатки
- `PUT /api/notes/{id}` — оновлення нотатки
- `DELETE /api/notes/{id}` — видалення нотатки
- `POST /api/notes/{id}/upload-image` — завантаження зображення

## Генерація превью

При завантаженні зображення до нотатки, Celery автоматично генерує три версії:
- **small**: 100x100 px
- **medium**: 400x400 px
- **big**: 800x800 px

Це відбувається асинхронно у фоновому режимі для швидкої роботи API.

## Розробка

### Запуск без Docker

```bash
# Встановлення залежностей
pip install -r requirements.txt

# Запуск міграцій
python manage.py migrate

# Запуск сервера
python manage.py runserver

# Запуск Celery
celery -A core worker --loglevel=info
```
