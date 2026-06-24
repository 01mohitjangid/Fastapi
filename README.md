# Address Book API

A minimal REST API for managing addresses — built with **FastAPI**, **SQLModel**
and **SQLite**. Addresses carry geographic coordinates, are validated on the way
in, and can be queried by proximity (all addresses within *N* kilometres of a
point).

> Built for the Eastvantage Python Developer assignment.

## Features

- Create, read, update and delete addresses (full CRUD)
- Coordinate validation (latitude −90..90, longitude −180..180)
- Persistent storage in a local SQLite database
- "Addresses within a distance" search using the haversine great-circle formula
- Interactive Swagger documentation at `/docs`

## Tech stack

| Concern        | Choice                                |
| -------------- | ------------------------------------- |
| Web framework  | FastAPI                               |
| ORM + schemas  | SQLModel (SQLAlchemy 2.0 + Pydantic 2)|
| Database       | SQLite                                |
| Server         | Uvicorn                               |
| Tests          | pytest + FastAPI TestClient           |

## Project layout

```
app/
├── core/      # configuration + logging
├── db/        # database engine and session
├── models/    # SQLModel ORM tables
├── schemas/   # request/response validation models
├── crud/      # database operations
├── api/       # HTTP routers
├── utils/     # helpers (distance maths)
└── main.py    # application entrypoint
tests/         # automated tests
```

## Setup & run

```bash
# 1. Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. (Optional) configure the app
cp .env.example .env

# 4. Run the development server
uvicorn app.main:app --reload
```

Then open the interactive docs at <http://127.0.0.1:8000/docs>.

## Running the tests

```bash
pytest
```

<!-- API reference and example requests are added in Step 4. -->
