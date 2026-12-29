# AI-Ready Task Manager API

A FastAPI application where every user registers, logs in and manages their own
tasks. It includes JWT authentication, a SQLite database, validation, a
background notification, tests and Swagger documentation.

"AI-ready" means that `GET /tasks/{id}/suggest` already has its final response
format, but returns a fixed text. No AI model is called.

## Setup

Python 3.10 or newer is recommended. From this folder:

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
python -m pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env
```

Then open `.env` and replace `SECRET_KEY` with your own random text. This
command creates one:

```bash
python -c "import secrets; print(secrets.token_hex(32))"
```

| Setting | Meaning | Default |
|---------|---------|---------|
| `SECRET_KEY` | Signs the login tokens | none, required |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Lifetime of a token | `30` |
| `DATABASE_URL` | Database address | `sqlite:///./tasks.db` |

## Run

```bash
uvicorn app.main:app --reload
```

Open <http://127.0.0.1:8000/docs>:

1. Create an account with `POST /auth/register`.
2. Click **Authorize** and enter the username and password. Leave the other
   fields empty.
3. Use the task endpoints.

The tasks are saved in `tasks.db`, so they are still there after a restart.

## Endpoints

| Method | Path | Description | Login |
|--------|------|-------------|-------|
| POST | `/auth/register` | Create an account | no |
| POST | `/auth/token` | Log in with form fields, get a token | no |
| GET | `/auth/me` | My profile | yes |
| POST | `/tasks/` | Create a task | yes |
| GET | `/tasks/` | List my tasks | yes |
| GET | `/tasks/{id}` | Get one task | yes |
| PATCH | `/tasks/{id}` | Change only the fields sent | yes |
| DELETE | `/tasks/{id}` | Delete a task | yes |
| GET | `/tasks/{id}/suggest` | Placeholder suggestion | yes |
| GET | `/health` | Health check | no |

## Errors

Domain errors (404 and 409) always have the same format:

```json
{"error": "NotFoundError", "message": "Task 99 not found", "status_code": 404}
```

Login and token errors (401) and validation errors (422) use FastAPI's standard
`detail` format.

## Tests

```bash
python -m pytest tests/ -v
```

The tests use a separate in-memory database, so they never change `tasks.db`.

## Project structure

```
app/
  __init__.py     loads .env before anything else
  main.py         creates the app: metadata, CORS, error handler, routers
  database.py     engine, session and get_db
  auth.py         password hashing, tokens and get_current_user
  exceptions.py   NotFoundError, DuplicateError and their handler
  models/         database tables: User and Task
  schemas/        request and response formats
  routers/        endpoints: auth and tasks
tests/            tests with an isolated database
```

## Design decisions

- **404 for the tasks of other users.** A 403 would reveal that the task exists.
- **One helper checks ownership.** All endpoints that use a task ID call
  `get_owned_task`, so the check cannot be forgotten in one of them.
- **One base class for domain errors.** A new error only needs a class name and a
  status code; the handler and the format stay the same.
- **The database detects duplicates.** The unique columns also protect against
  two registrations at the same moment.
