# FlowerBuro AI Bot

AI-продавец для Instagram Direct. Автоматически обрабатывает заказы цветов через Dify workflow.

## Структура проекта

```
app/
├── main.py              # FastAPI app, lifespan, middleware
├── config.py            # ENV переменные и константы
├── core/
│   ├── clients.py       # HTTP-клиенты (ig, dify)
│   └── state.py         # In-memory хранилище
├── api/
│   ├── webhook.py       # Instagram webhook
│   ├── chat.py          # Web чат API
│   ├── payment.py       # Finik оплата
│   └── health.py        # Health check
├── services/
│   ├── dify.py          # Dify streaming client
│   ├── instagram.py     # Instagram отправка
│   ├── parser.py        # JSON парсинг ответов
│   └── processor.py     # Главная логика обработки
└── models/
    └── schemas.py       # Pydantic модели
```

## Локальный запуск

```bash
# 1. Клонируй и создай виртуальное окружение
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
.venv\Scripts\activate     # Windows

# 2. Установи зависимости
pip install -r requirements.txt

# 3. Скопируй и заполни .env
cp .env.example .env

# 4. Запусти
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

## Docker деплой

```bash
# Собрать и запустить
docker compose up -d --build

# Посмотреть логи
docker compose logs -f

# Остановить
docker compose down
```

## API Endpoints

| Метод | URL | Описание |
|-------|-----|----------|
| GET | `/webhook` | Facebook webhook verification |
| POST | `/webhook` | Instagram messages handler |
| POST | `/api/chat` | Web chat interface |
| POST | `/create-payment` | Finik payment creation |
| GET | `/health` | Health check |

## Переменные окружения

| Переменная | Описание |
|-----------|----------|
| `VERIFY_TOKEN` | Токен верификации webhook |
| `FB_PAGE_ACCESS_TOKEN` | Токен доступа Facebook Page |
| `IG_ACCOUNT_ID` | ID Instagram аккаунта |
| `FB_APP_SECRET` | Secret Facebook App |
| `DIFY_API_KEY` | API ключ Dify |
| `DIFY_BASE_URL` | URL Dify API |
| `API_KEY` | Finik API Key |
| `ACCOUNT_ID` | Finik Account ID |
| `PRIVATE_KEY_PEM` | Finik Private Key |
