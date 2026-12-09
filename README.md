# AppMonitor — система мониторинга веб-приложений

Учебный проект команды из двух человек: один отвечает за React frontend, второй — за FastAPI backend. Backend сохраняет пользователей, мониторы, описания и результаты проверок в SQLite. Администратор видит свои мониторы; супер-администратор видит все. Активные мониторы проверяются по интервалу, проверку также можно запустить кнопкой во frontend.

## Требования

- Windows 10/11 или Linux
- Node.js 20 или новее и npm
- Python 3.11 или новее
- Git

## Сборка и запуск на Windows

Открой два терминала VS Code в корне `AppMonitor`.

### 1. Backend

В первом терминале:

```powershell
cd .\backend
py -m venv .venv
.\.venv\Scripts\Activate.ps1
py -m pip install -r requirements.txt
Copy-Item .env.example .env
py run.py
```

Backend будет доступен на `http://127.0.0.1:8000`. Проверка запуска: `http://127.0.0.1:8000/health`; документация API: `http://127.0.0.1:8000/docs`.

Начальные локальные учётные записи после копирования `.env.example`:

- администратор 1: `admin` / `admin123`;
- администратор 2: `admin2` / `admin123`;
- супер-администратор: `superadmin` / `super123`.

Это простые учебные пароли для локального показа проекта. Оба администратора управляют только своими мониторами; супер-администратор видит мониторы обоих. Войди под `admin` и `admin2`, добавь по монитору, затем войди под `superadmin` и покажи общий список: в шапке будет подпись «Суперадминистратор». Если база уже создана, скопируй свежий `.env.example` поверх `backend/.env` и перезапусти backend: заданные в `.env` учётные записи и пароли обновятся, сохранённые мониторы останутся. Перед публикацией замени учебные пароли и `APP_SECRET_KEY` в `backend/.env`.

### 2. Frontend

Во втором терминале:

```powershell
cd .\frontend
npm ci
npm run dev
```

Открой адрес, показанный Vite (обычно `http://localhost:3000`). В `frontend/vite.config.js` настроен прокси `/api` на backend `127.0.0.1:8000`. Для входа и работы с мониторами backend должен быть запущен.

## Запуск на Linux

В первом терминале из корня проекта:

```bash
cd backend
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
python run.py
```

Во втором терминале из корня проекта:

```bash
cd frontend
npm ci
npm run dev
```

## Структура

```text
AppMonitor/
├── README.md
├── .gitignore
├── frontend/                    # React + Vite + Vitest
│   ├── package.json
│   ├── package-lock.json
│   └── src/
│       ├── api/
│       ├── components/
│       ├── hooks/
│       ├── pages/
│       └── __tests__/
└── backend/                     # FastAPI + SQLite + pytest + Locust
    ├── .env.example
    ├── requirements.txt
    ├── run.py
    ├── app/
    │   ├── main.py
    │   ├── config.py
    │   ├── database.py
    │   ├── schemas.py
    │   ├── schemas_auth.py
    │   ├── routers/
    │   └── services/
    └── tests/
        ├── backend/
        ├── security/
        ├── integration/
        └── load/
```

## API и функциональность

- `POST /auth/login`, `GET /auth/me` — вход и текущий пользователь;
- `GET/POST /monitors/`, `GET/PUT/DELETE /monitors/{id}` — список и CRUD мониторов;
- `POST /monitors/{id}/check` — ручная проверка сайта;
- `GET /alerts/` — список ошибок проверок;
- `GET /health` — smoke-test развёртывания.

Описание, адрес, HTTP-метод, ожидаемый статус, интервал и статус последней проверки сохраняются в SQLite. Администратор видит собственные мониторы, супер-администратор — все. Для проверки разрешены только публичные HTTP/HTTPS адреса; обращения к localhost и частным IP блокируются.

## Тестирование

Frontend — из корня:

```powershell
cd .\frontend
npm test -- --run
npm run build
```

Backend — из корня:

```powershell
cd .\backend
py -m pytest -q
py -m pytest tests/security -q
```

Тесты backend проверяют запуск API, схему OpenAPI, вход, CRUD и сохранение описания, выполнение проверки, отказ без токена, изоляцию мониторов между ролями, доступ супер-администратора к мониторам двух администраторов, хеширование паролей и блокировку локальных адресов. Frontend-тесты проверяют вход через backend, отображение компонентов и передачу описания в API.

## Нагрузочное тестирование

Запусти backend, затем из папки `backend` выполни:

```powershell
locust -f tests/load/locustfile.py --headless -u 10 -r 2 -t 20s --host http://127.0.0.1:8000
```

Параметры: 10 виртуальных пользователей, запуск по 2 пользователя в секунду, длительность 20 секунд. Фактический результат последнего локального прогона записан в `docs/load-test-results.md`.

## Git, роли и ревью

Создай пустой удалённый репозиторий на GitHub/GitLab, затем в корне проекта:

```bash
git init -b main
git add frontend README.md .gitignore
git commit -m "feat(frontend): initialize React client"
git remote add origin https://github.com/username/AppMonitor.git
git push -u origin main
```

В команде замени `username` в адресе на свой GitHub-логин или укажи URL репозитория GitLab. Backend-участник клонирует репозиторий, создаёт ветку `backend-initial`, добавляет `backend/`, фиксирует изменения отдельным коммитом и открывает Pull Request. Frontend-участник проводит review до слияния. Настройте `git config user.name` и `git config user.email` на реальные данные каждого участника. Архив содержит исходники, но не удалённый Git-репозиторий и не ваши командные коммиты. Docker не добавлен.

## Границы проверки безопасности

Добавлены автоматические проверки паролей, bearer-токенов, доступа между ролями и блокировки локальных сетевых адресов. Это лишь базовые учебные проверки, а не полный внешний аудит системы.
