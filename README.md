# Library Management API

A RESTful backend application built using FastAPI and MySQL to manage library books, users, borrowing and returning operations with secure authentication and role-based authorization.

## Features

- Book management with CRUD operations
- User registration and login
- JWT-based authentication
- Argon2 password hashing
- Role-Based Access Control (RBAC)
- Book borrowing and returning
- Inventory and overdue book tracking
- Database transaction management
- Nested Pydantic response models
- Automated API testing using Pytest
- Interactive API documentation

## Tech Stack

- **Language:** Python
- **Framework:** FastAPI
- **Database:** MySQL
- **ORM:** SQLAlchemy
- **Validation:** Pydantic
- **Authentication:** JWT, Argon2
- **Database Migrations:** Alembic
- **Testing:** Pytest, HTTPX

## Project Structure

```
library-management-api/
├── main4.py
├── database.py
├── models.py
├── schemas.py
├── security.py
├── routers/
│   ├── books.py
│   ├── users.py
│   └── borrow.py
├── alembic/
├── alembic.ini
├── test_api.py
├── test_database.py
├── requirements.txt
└── README.md
```

## Installation

Clone the repository:

```bash
git clone https://github.com/pranayreddy-08/library-management-api.git
cd library-management-api
```

Install dependencies inside a virtual environment:

```bash
pip install -r requirements.txt
```

Create a MySQL database named `library_db` and configure a `.env` file with the database credentials, JWT secret key, algorithm and token expiration settings.

Apply database migrations:

```bash
alembic upgrade head
```

Run the application:

```bash
uvicorn main4:app --reload
```

## API Documentation

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Testing

Create and initialize a separate `library_test_db` database before running database-integrated tests.

```bash
pytest -v
```

## Author

**Pranay Reddy**

GitHub: https://github.com/pranayreddy-08
