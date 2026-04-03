flowerburo/
├── app/
│   ├── __init__.py
│   ├── main.py              # FastAPI app, lifespan, middleware
│   ├── config.py            # Все ENV переменные и константы
│   ├── core/
│   │   ├── __init__.py
│   │   ├── clients.py       # Глобальные HTTP-клиенты (ig_client, dify_client)
│   │   └── state.py         # In-memory хранилище (sessions, dedup, rate_limit)
│   ├── api/
│   │   ├── __init__.py
│   │   ├── webhook.py       # GET/POST /webhook (Instagram)
│   │   ├── chat.py          # POST /api/chat (Web)
│   │   ├── payment.py       # POST /create-payment (Finik)
│   │   └── health.py        # GET /health
│   ├── services/
│   │   ├── __init__.py
│   │   ├── dify.py          # call_dify() — streaming SSE
│   │   ├── instagram.py     # ig_send(), send_typing(), send_plain_text(), etc.
│   │   ├── parser.py        # parse_json_response(), parse_buttons(), etc.
│   │   └── processor.py     # process_and_reply() — главная логика
│   └── models/
│       ├── __init__.py
│       └── schemas.py       # Pydantic модели
├── finik.py                 # Finik клиент (не трогаем)
├── authorizer.py            # Signer (не трогаем)
├── .env
├── .gitignore
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── README.md
