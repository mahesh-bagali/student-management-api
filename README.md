# Student Management API

A production-style REST API for managing students, courses, and course enrollments, built using **Python, FastAPI, PostgreSQL, and Redis**.

The project demonstrates backend engineering concepts including authentication, role-based authorization, database relationships, caching, migrations, validation, automated testing, and Docker deployment.

## Live Demo

- **API Documentation:** https://student-management-api-sg.onrender.com/docs
- **Source Code:** https://github.com/mahesh-bagali/student-management-api

## Features

### Student and Course Management
- Create, retrieve, update, and delete student records.
- Manage courses and student-course enrollments.
- Many-to-many relationships between students and courses.
- Pagination, filtering, searching, and sorting.

### Authentication and Security
- JWT access and refresh token authentication.
- Password hashing using Argon2.
- Role-based access control (RBAC).
- Protected endpoints and authorization.
- Request validation and structured error handling.

### Database and Performance
- PostgreSQL database integration.
- SQLModel and SQLAlchemy ORM.
- Alembic database migrations.
- Redis caching for frequently accessed data.
- Cache expiration and cache invalidation.

### Additional Features
- Dependency injection using FastAPI Depends.
- Background tasks.
- File uploads and Cloudinary integration.
- Request logging middleware.
- Rate limiting.
- WebSocket support.
- OpenAPI documentation.
- Automated testing with Pytest.

## Tech Stack

| Category | Technologies |
|---|---|
| Language | Python |
| Framework | FastAPI |
| Database | PostgreSQL |
| ORM | SQLModel, SQLAlchemy |
| Validation | Pydantic |
| Caching | Redis |
| Authentication | JWT, Argon2 |
| Migrations | Alembic |
| Testing | Pytest |
| Containerization | Docker, Docker Compose |
| Deployment | Render, Neon |

## Architecture Overview

```text
             Client
                |
                v
          FastAPI Application
                |
       +--------+---------+
       |        |         |
       v        v         v
 Authentication API    Middleware
       |        |
       v        v
      JWT    Business Logic
                |
          +-----+------+
          |            |
          v            v
      PostgreSQL     Redis
          |
          v
     Student / Course
       Relationships
```

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/mahesh-bagali/student-management-api.git
cd student-management-api
```

### 2. Create a virtual environment

Windows:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using the environment variable names and configuration documented in the project.

Configure your PostgreSQL database and other required services.

### 5. Run database migrations

```bash
alembic upgrade head
```

### 6. Start the application

```bash
uvicorn app.main:app --reload
```

The application will be available at:

```text
http://127.0.0.1:8000
```

API documentation:

```text
http://127.0.0.1:8000/docs
```

## Testing

Run the automated tests:

```bash
pytest
```

The latest documented test run passed 25 tests.

## What I Learned

- Designing RESTful APIs using FastAPI.
- Implementing JWT authentication and RBAC.
- Managing relational databases and migrations.
- Improving API performance using Redis caching.
- Building reusable services with dependency injection.
- Containerizing applications using Docker.
- Writing automated backend tests.
- Deploying and maintaining backend applications.

## Author

**Mahesh Bagali**

- Portfolio: https://mahesh-bagali.github.io/
- GitHub: https://github.com/mahesh-bagali
- LinkedIn: https://www.linkedin.com/in/mahesh-bagali/
- Email: mahesh.bagali.dev@gmail.com

---

*Built with Python and FastAPI.*
