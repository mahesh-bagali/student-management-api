# Student Management API

A production-deployed REST API built with **Python, FastAPI, PostgreSQL, SQLModel, and Redis** for managing students, courses, and user authentication.

This project demonstrates backend development skills including REST API design, JWT authentication, role-based authorization, database management, Redis caching, asynchronous operations, automated testing, and Docker deployment.

## Live Demo

- **Live API:** https://student-management-api-sg.onrender.com
- **Swagger Documentation:** https://student-management-api-sg.onrender.com/docs
- **ReDoc:** https://student-management-api-sg.onrender.com/redoc

## Key Features

- **Student Management:** Complete CRUD operations for students and courses.
- **Course Enrollment:** Many-to-many relationships between students and courses.
- **Authentication:** JWT access and refresh tokens with Argon2 password hashing.
- **Authorization:** Role-based access control for regular users and administrators.
- **Email Protection:** Case-insensitive email handling and database-level unique email constraint.
- **Search and Pagination:** Student search, filtering, sorting, and pagination.
- **Redis Caching:** Cache student lists and individual student records with TTL-based expiration.
- **Cache Invalidation:** Automatically invalidate relevant cached data after create, update, and delete operations.
- **Cloudinary:** Student profile photo uploads.
- **Async Database:** Asynchronous database operations.
- **Background Tasks:** Process tasks outside the main request-response cycle.
- **Middleware:** Request logging and response-time tracking.
- **Rate Limiting:** Protect API endpoints from excessive requests.
- **WebSockets:** Real-time communication support.
- **Database Migrations:** Schema management using Alembic.

## Tech Stack

| Category | Technology |
|---|---|
| Language | Python |
| Framework | FastAPI |
| ORM | SQLModel |
| Database | PostgreSQL |
| Caching | Redis |
| Authentication | JWT |
| Password Hashing | Argon2 |
| Migrations | Alembic |
| Image Storage | Cloudinary |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Deployment | Render |
| Version Control | Git, GitHub |

## Project Structure

```text
fastapi/
├── alembic/
│   └── versions/
├── dependencies/
├── routers/
├── services/
├── main.py
├── database.py
├── async_database.py
├── redis_client.py
├── config.py
├── security.py
├── schemas.py
├── exceptions.py
├── rate_limiter.py
├── Dockerfile
├── compose.yaml
├── requirements.txt
└── test_*.py
```

## Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/mahesh-bagali/student-management-api.git
cd student-management-api
```

### 2. Create and activate a virtual environment

```bash
python -m venv .venv
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=your_postgresql_database_url
SECRET_KEY=your_secret_key
REDIS_URL=redis://localhost:6379/0

CLOUDINARY_CLOUD_NAME=your_cloudinary_cloud_name
CLOUDINARY_API_KEY=your_cloudinary_api_key
CLOUDINARY_API_SECRET=your_cloudinary_api_secret
```

Replace placeholders with your actual credentials. Never commit `.env` to GitHub.

### 5. Run database migrations

```bash
python -m alembic upgrade head
```

### 6. Start the application

Make sure PostgreSQL and Redis are running.

```bash
uvicorn main:app --reload
```

Local API: `http://127.0.0.1:8000`

Swagger: `http://127.0.0.1:8000/docs`

## Docker Setup

Build and start the application:

```bash
docker compose up -d --build
```

Check containers:

```bash
docker compose ps
```

View logs:

```bash
docker compose logs -f api
```

Stop the Compose application:

```bash
docker compose down
```

## Redis Caching

Redis improves API performance by reducing repeated PostgreSQL queries.

**Caching workflow:**

1. Check Redis before querying PostgreSQL.
2. Return cached data on a cache HIT.
3. Query PostgreSQL on a cache MISS.
4. Store the result in Redis with a 60-second TTL.
5. Invalidate relevant cache entries after student data changes.

The implementation supports student list caching, individual student caching, query-specific cache keys, and cache invalidation.

## Testing

The project uses Pytest for automated testing.

Run tests:

```bash
python -m pytest -v
```

**Latest recorded result: 25 tests passed.**

## Deployment Architecture

| Service | Purpose |
|---|---|
| Render | FastAPI hosting |
| Neon PostgreSQL | Cloud database |
| Render Redis | Caching |
| Cloudinary | Profile photo storage |

## Repository

**GitHub:** https://github.com/mahesh-bagali/student-management-api

## Author

**Mahesh Bagali**

GitHub: https://github.com/mahesh-bagali